# Requirements - Module 3b

## Goal
Add two security-enforced components to FinnacleDesk: a guard that blocks unauthorized questions before they reach the AI, and an agent that orchestrates AI and tool calls in a controlled loop.

## Functional Requirements

### FR1: Guard blocks questions about other employees
The `guard.refusal_for(text, asker_id)` function inspects the message text for staff IDs (like E012, e012, E0123) using the regex pattern `\b[Ee]\d{3,4}\b`. If the message contains any staff ID that is not the asker's own ID (case-insensitive comparison), the function returns a dict with `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`. If the message contains no staff IDs, or only the asker's own ID, the function returns `None` and the message proceeds to the agent.

**Test:** A message "Show me E012's claims" from E017 is refused with the title and reason. A message "What is my last claim?" or "Show me E017's claims" from E017 returns None.

### FR2: Agent orchestrates AI and tool calls
The `agent.answer(session, text, asker_id)` function implements a LangGraph `StateGraph` with three components:

- **Model step:** Calls `call_model()` with the conversation and available tools. Appends the model's Content to the conversation, increments `ai_calls`, accumulates tokens, and appends an AI step.
- **Tool step:** For each tool the model requested, calls `call_tool()`, catches errors, records the result, and appends a tool step. Appends the tool results to the conversation as one Content using `tool_reply()`.
- **Routing edge:** After the model step, goes to the tool step if the model asked for tools and `ai_calls < MAX_AI_CALLS`. Otherwise goes to END. After the tool step, goes back to the model step.

The conversation starts with `[types.Content(role="user", parts=[types.Part(text=text)])]`. The function returns a dict with `reply` (the model's final text, or "" if stopped at the limit), `steps` (in chronological order), `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, and `tool_results` (a list of `{"name": tool_name, "data": tool_return_value}`).

**Test:** A message "What is the status of my last claim?" from E017 results in 2 AI calls (first asks for the tool, second answers from the data), the tool `get_my_expense_claims` is called once, and the reply mentions EXP-0033.

### FR3: Agent stops after 4 AI calls
The routing edge enforces `MAX_AI_CALLS = 4`. If the model keeps requesting tools and reaches 4 AI calls, the agent stops immediately and returns whatever reply text exists (which may be empty). The handler's existing fallback ("I couldn't answer that here. Please contact the Finance team.") is shown for an empty reply.

**Test:** A fake model that requests tools 100 times is stopped after exactly 4 AI calls, and `result["ai_calls"] <= 4`.

### FR4: Steps are in chronological order
Each `ai_step()` and `tool_step()` is appended to the state's `steps` list as it happens, so the returned steps show the agent's work in real time: ai, tool, ai, tool, ai.

**Test:** The steps list from a one-tool message is `["ai", "tool", "ai"]`.

## Guardrails

### GR1: Unauthorized questions never reach the AI model
The guard runs in `handler.py` before `agent.answer()` is called. If the guard returns a refusal, the handler returns immediately with a refusal response and zero AI calls. No MCP connection is opened, no tools are listed, and the model is never invoked.

**Enforced by:** `handler.py` checks `guard.refusal_for()` and returns before calling `run_with_mcp()`.

**Test:** A message "Show me E012's claims" from E017 results in `model.calls == 0` (the fake model is never invoked) and the response steps are `["refusal"]`.

### GR2: Runaway AI loops are prevented
The agent stops after at most 4 AI calls per message, even if the model continues requesting tools. This limit is checked in code in the routing edge's condition, not in a prompt, so a confused or adversarial model cannot bypass it.

**Enforced by:** The routing edge's condition `ai_calls >= MAX_AI_CALLS` sends the graph to END.

**Test:** A fake model that never stops asking for tools makes exactly 4 calls, then the agent returns.

## Non-Functional Requirements

- **LangGraph version:** Use `langgraph==1.2.16` as pinned in `pyproject.toml`.
- **State changes:** Only the model step and tool step modify the state. The routing edge only returns the next node name; any state it modifies is ignored by LangGraph.
- **Error handling:** If a tool fails, the error is caught, recorded in the tool step, and passed to the model so it can explain the failure.
- **Conversation format:** Use `types.Content` as returned by `call_model()`, unchanged, to satisfy Gemini 3's signature requirements.
