# Execution Plan - Module 3b

## Files to change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`:
- Use regex `\b[Ee]\d{3,4}\b` to find all staff IDs in the text
- Extract the asker's ID digits for case-insensitive comparison
- If any found ID is not the asker's, return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`
- Otherwise return `None`

### 2. `agent.py`
Fill in `answer(session, text, asker_id)`:
- Import `langgraph` components: `StateGraph`, `END`, `MessagesState` (or define a custom TypedDict)
- Define the state structure with conversation, ai_calls, tokens, steps, tool_results, reply
- Write `run_model_step(state)`: call `list_tools()`, call `call_model()`, update state, return updated state
- Write `run_tool_step(state)`: for each tool call, call `call_tool()`, catch errors, update state, return updated state
- Write `route_after_model(state)`: return "tools" if tool_calls exist and ai_calls < MAX_AI_CALLS, else END
- Build the graph: add nodes for model and tool steps, add conditional edge from model, add edge from tools back to model
- Compile and invoke the graph with the initial state
- Extract and return the final result dict

## Tests to write
No new test file needed. The locked test file `tests/test_module3b.py` covers all requirements.

## What we will NOT do
- Conversation memory across messages (the full build has this)
- Asking the user questions back (not in this module's scope)
- A YAML allow-list of approved questions (mentioned in rules, but not built here)
- Changing any given files: `mcp_runtime.py`, `model_tools.py`, `handler.py`, or the test file
- Adding more than the two required functions
