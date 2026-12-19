# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. The chat page in index.html sends each message to our FastAPI server in main.py, which passes it to handle() in handler.py to verify the employee and run our guard before starting the LangGraph agent in agent.py over a fresh MCP connection to server.py. Separating the UI, HTTP handler, agent loop, and MCP tool server keeps each part small and testable, and I would not add extra infrastructure like a background queue or separate microservices since one local request handles everything cleanly—for example, when Karan (E017) asks about his last claim, the trace shows just 3 steps (Asked Gemini (AI call 1) → Called get_my_expense_claims → Asked Gemini (AI call 2)), using 1,180 tokens in 3.87 seconds. We also deliberately held off on adding conversation memory or a separate YAML tool allow-list here so the core agent loop stays simple to reason about.
2. Instead of letting Gemini answer from memory, handler.py searches our 12 indexed handbook rules first, hands Gemini only the top 5 matching passages, and tells it to cite those rule IDs. Then found_rule_ids() in handbook_search.py checks every rule ID in the reply against the IDs the search actually found—so a made-up rule like FIN-099 is dropped and never shown as a source. On top of that, handler.py sets the confidence label from the top cited rule's similarity score ("verified" when it is at least 0.7, "partial" below that, or "unsure" if no real rule was cited).
3. The agent is never allowed to look up another employee's claims or keep calling tools in an endless loop, and those boundaries are enforced in Python code rather than just in a prompt. First, guard.refusal_for() in guard.py catches any other employee ID case-insensitively before any model call runs—so when Karan (E017) asks "Show me e012's claims", it returns a single "Only your own claims" refusal step with 0 AI calls and 0 tool calls. Second, get_my_expense_claims in server.py accepts zero input arguments and reads asker_id only from the request's hidden _meta, while route_after_model() in agent.py stops any message after at most 4 AI calls (MAX_AI_CALLS = 4).
4. If the Gemini API fails or gets busy, gemini_client.py automatically retries up to 3 times, waiting a little longer between each try (1 second, then 2 seconds), so a brief hiccup doesn't break the chat. If all 3 attempts fail, it hands the error back to handler.py, which logs what happened and shows a friendly apology asking them to try again in a moment. 
5.
6. To find relevant rules by meaning rather than exact keywords, search() in handbook_search.py relies on vector similarity with top-k retrieval: it embeds the question into a vector and pulls the 5 closest rule passages from ChromaDB by cosine distance (converted to a 0 to 1 score). Then found_rule_ids() builds a Python set of the rule IDs those search results returned, so checking whether each cited ID is real takes a single lookup no matter how large the handbook grows. Alongside that, gemini_client.py uses exponential backoff across up to 3 attempts (1 second then 2 seconds) to give a busy API room to recover.
7. For a single question right now, the desk makes one call to Gemini 3.5 Flash Lite and reads the exact token count straight from the model's response instead of guessing. For the first test question ("What is FinnacleDesk?"), that single answer used 82 tokens (44 for the prompt and 38 for the reply) and took 2.3 seconds.
8.
