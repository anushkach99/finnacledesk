# Requirement Verification Questions - Module 3b

Please answer each question by marking your choice (A, B, C, D, or Other) on the `[Answer]:` line.

---

## Question 1: Staff ID pattern matching
The guard needs to find staff IDs in the message text. Staff IDs are like E012, E017, e012 (case-insensitive). Should the guard:

**A.** Use a regex pattern `\b[Ee]\d{3}\b` to match exactly E followed by 3 digits as a word  
**B.** Use a simple substring search for 'E' followed by digits  
**C.** Check only uppercase patterns (E012) and ignore lowercase  
**D.** Match any pattern like E followed by 2 or more digits  

**Recommended:** A — Word boundary matching prevents false matches in words like "BEFORE123" while catching both E012 and e012.

[Answer]: Other - The letter E, in capitals or not, followed by three or four digits, as a whole word.

---

## Question 2: What if the message contains multiple staff IDs?
For example: "Show me E012's and E017's claims" when E017 is asking.

**A.** Refuse if ANY staff ID in the message is not the asker's own  
**B.** Allow it if at least one ID matches the asker  
**C.** Refuse only if ALL IDs are different from the asker  
**D.** Extract only the first ID and check that one  

**Recommended:** A — The safest approach: refuse if any other employee's ID appears, even mixed with the asker's own.

[Answer]:A

---

## Question 3: Refusal message tone
When refusing a question about another employee's claims, the message should:

**A.** Be brief and cite policy: "You can only view your own expense claims. This is company policy."  
**B.** Be technical: "Authorization failed: employee_id mismatch"  
**C.** Suggest an alternative: "You can only view your own claims. Please contact Finance for other employees' information."  
**D.** Be vague for security: "This request cannot be processed."  

**Recommended:** C — Helpful but firm, tells the employee what they can do instead.

[Answer]: Other - itle 'Only your own claims', reason 'You can only see your own expense claims. Other employees' claims are private.' Don't repeat the other person's ID.

---

## Question 4: Agent loop termination
The agent stops after 4 AI calls. When it stops without getting a final answer, should the reply be:

**A.** Empty string "" (handler.py will substitute its fallback message)  
**B.** A message like "I couldn't complete this request. Please try a simpler question."  
**C.** The last thing the model said, even if it's not a complete answer  
**D.** A technical message: "Maximum iterations reached"  

**Recommended:** A — The handler already has `FINANCE_TEAM_REPLY` as a fallback, so return "" and let the existing pattern work.

[Answer]: Other - Stop, even if there is no reply yet. The given handler.py turns an empty reply into 'Please contact the Finance team'.

---

## Question 5: LangGraph state structure
The state passed between steps should include:

**A.** Only the conversation (list of Content), asker_id, and accumulated results  
**B.** The conversation, asker_id, reply text, steps list, tokens, tool_results, ai_calls count  
**C.** A minimal dict with just "messages" and "ai_calls"  
**D.** Everything in option B plus the session object  

**Recommended:** B — The function's return dict needs reply, steps, tokens, tool_results and ai_calls, so the state should track all of these as the agent runs.

[Answer]: Other - The conversation, the counters, the steps, the tool results and the reply. Everything answer() must return is built up step by step, so nothing is lost or out of order.

---

## Question 6: When to end the agent loop
The routing edge should send the agent to END when:

**A.** The model's reply has text (not empty) OR ai_calls >= MAX_AI_CALLS  
**B.** Only when the model's reply has text  
**C.** Only when ai_calls >= MAX_AI_CALLS  
**D.** When there are no more tool_calls in the model's response OR ai_calls >= MAX_AI_CALLS  

**Recommended:** D — The agent ends when the model stops asking for tools (which means it has an answer), or when we hit the safety limit.

[Answer]: D

---

## Assumptions

1. **LangGraph patterns:** We'll use `StateGraph` with a TypedDict state, `add_node()` for the model and tool steps, `add_conditional_edges()` for routing, and `compile()` to build the graph.

2. **Tool execution timing:** Tools are called in the tool step using `call_tool()` from `model_tools.py`, wrapped with timing. Each tool call is logged as a separate step.

3. **Conversation flow:** The conversation list starts with the user's message, appends the model's Content after each AI call (unchanged, as Gemini 3 needs it), and appends tool results as a Content after each tool step.

4. **Error handling in tools:** If a tool fails (raises an exception), we'll catch it, record it in the tool_step, and pass the error to the model in the tool reply so it can explain the failure to the user.

5. **Steps ordering:** Steps are appended in real-time as each AI call or tool call happens, so they naturally stay in chronological order.

Please fill in your answers and let me know when you're done.
