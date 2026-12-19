# Code Generation Plan - Module 3b

## guard.py

- [x] Import `re` for regex pattern matching
- [x] In `refusal_for(text, asker_id)`:
  - [x] Define the pattern `\b[Ee]\d{3,4}\b` to find staff IDs
  - [x] Use `re.findall()` to extract all staff IDs from the text
  - [x] Extract the asker's ID number (digits only) for case-insensitive comparison
  - [x] Check if any found ID (case-insensitive) is not the asker's
  - [x] If unauthorized ID found, return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`
  - [x] Otherwise return `None`

## agent.py

- [x] Import required components: `StateGraph`, `END` from `langgraph.graph`, `TypedDict` from `typing`, and helpers from `model_tools`
- [x] Define `AgentState` TypedDict with fields: `conversation` (list), `session` (ClientSession), `asker_id` (str), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `steps` (list), `tool_results` (list), `reply` (str), `last_tool_calls` (list)
- [x] Write `run_model_step(state: AgentState) -> AgentState`:
  - [x] Get available tools with `await list_tools(state["session"])`
  - [x] Call the model with `await call_model(state["conversation"], tools)`
  - [x] Append the model's Content to the conversation
  - [x] Increment `ai_calls` by 1
  - [x] Add tokens to running totals
  - [x] Append `ai_step(ai_calls, result)` to steps
  - [x] Store `result["text"]` as the reply (overwrites previous)
  - [x] Store `result["tool_calls"]` in `last_tool_calls`
  - [x] Return updated state
- [x] Write `run_tool_step(state: AgentState) -> AgentState`:
  - [x] For each tool call in `state["last_tool_calls"]`:
    - [x] Record start time
    - [x] Try calling `await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])`
    - [x] Catch any exception as an error
    - [x] Record elapsed time
    - [x] Append `{"name": call.name, "data": result_or_error}` to `tool_results`
    - [x] Append `tool_step(call.name, result_or_error, seconds)` to steps
  - [x] Build tool reply message with `tool_reply(list of (call, result) tuples)`
  - [x] Append the tool reply Content to the conversation
  - [x] Clear `last_tool_calls`
  - [x] Return updated state
- [x] Write `route_after_model(state: AgentState) -> str`:
  - [x] If `state["last_tool_calls"]` is not empty and `state["ai_calls"] < MAX_AI_CALLS`, return `"tools"`
  - [x] Otherwise return `END`
- [x] In `answer(session, text, asker_id)`:
  - [x] Build the graph: `StateGraph(AgentState)`
  - [x] Add node `"model"` with `run_model_step`
  - [x] Add node `"tools"` with `run_tool_step`
  - [x] Add conditional edge from `"model"` using `route_after_model`
  - [x] Add edge from `"tools"` back to `"model"`
  - [x] Set `"model"` as the entry point
  - [x] Compile the graph
  - [x] Create initial state with the user's message as the conversation
  - [x] Invoke the graph with the initial state
  - [x] Extract and return dict with `reply`, `steps`, `ai_calls`, tokens, and `tool_results`
