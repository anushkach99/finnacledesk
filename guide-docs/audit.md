# Module 2 Audit Trail

## Start, 2026-12-18T15:42:15Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how retrieval-augmented generation (RAG) works, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Module 1 works: every message reaches `handle(message, asker)` in `handler.py`, which asks Gemini and shows the reply with its token counts.

In this module the desk answers Finance questions from the company's handbook instead of from Gemini's memory. A finance team must be able to check every answer, so the desk finds the handbook rules closest to the question, gives them to Gemini, and shows as sources only the rules that the search really found. A rule ID that Gemini makes up, such as FIN-099, must never appear as a source.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `build_index.py`: downloads the handbook (falling back to the saved copy in `handbook/`), cleans it, embeds each rule with Gemini (one `types.Content` per text) and stores it in Chroma. Only `split_into_rules()` is yours; it uses the given `RULE_ID_PATTERN`.

- `handbook_search.py`: `open_collection()` opens the index, and `embed_question()` turns a question into a vector. `search()` and `found_rule_ids()` are yours.

- `handler.py`: searches the handbook, gives the passages to Gemini, and uses `found_rule_ids()` to decide which rules to show as sources.

- `tests/test_module2.py`: the tests your work must pass. They use the saved handbook, a fake embedder and a throwaway index, so they need no key. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill three functions, as their docstrings describe:

1. `split_into_rules(text)` in `build_index.py`: one passage per rule, with rule_id, title, text and full_content.

2. `search(question)` in `handbook_search.py`: the TOP_K closest passages, best first, each with a score from 0 to 1.

3. `found_rule_ids(reply, passages)` in `handbook_search.py`: the rule IDs the reply names that the search found, in the order the reply first names them.

</task>

<rules>

- A rule's text runs from the end of its heading to the start of the next heading, so no rule swallows the next one.

- The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1.

- `found_rule_ids()` is plain Python: no AI call. An ID the search didn't find is never returned.

- Don't change the given helpers, the download or the embedding, and keep `chromadb` at 1.5.9 as pinned. If you think a version is wrong, check PyPI rather than your memory.

- Keys stay in `.env`; never print them.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module2.py` passes (the live test is skipped).

2. `uv run build_index.py` ends with "Rules indexed: 12".

3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and its citations list only FIN-001 or other rules the reply names.

4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the three functions; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Created guide-state.md and audit.md, read existing code and tests.

**Decision:** Starting Module 2 - RAG over the handbook. Will proceed to Requirements stage next.

## Requirements, 2026-12-18T15:49:36Z
**Student said:** "yes"

**Done:** Approved to proceed to Requirements stage.

**Decision:** Writing requirement verification questions.

## Requirements (Questions Answered), 2026-12-18T16:09:54Z
**Student said:** "i'm done answering allqns"

**Done:** Student answered all 6 verification questions. Design confirmed: skip non-rule headings, include empty rules, clamp scores [0,1], each ID once at first mention, exact case matching, return empty list if no results.

**Decision:** Questions answered. Writing requirements document.

## Requirements (Approval), 2026-12-18T16:09:54Z
**Student said:** "yes"

**Done:** Requirements document written and checked against checklist. All 3 Must items PASS: FR1 (split 12 rules), FR2 (semantic search with scores 0-1), FR3 (filter hallucinated IDs). Includes 3 guardrails with enforcement.

**Decision:** Requirements approved. Proceeding to Execution Plan.

## Execution Plan, 2026-12-18T16:12:44Z
**Student said:** "How do you plan to make sure a made-up rule ID is never kept?"

**Done:** Explained the three-step filter in found_rule_ids(): extract IDs from reply, build set from passages, keep only intersection. Showed example where FIN-099 (made-up) is dropped while FIN-001 (found) is kept.

**Decision:** Clarification provided on hallucination prevention mechanism.

## Execution Plan (Approval), 2026-12-18T16:12:44Z
**Student said:** "approved"

**Done:** Execution plan written and checked against checklist. All 2 Must items PASS: only 3 functions change, given parts unchanged. Plan lists files to change, tests to run, what will NOT be done, and implementation order.

**Decision:** Execution plan approved. Proceeding to Code Generation Plan.

## Code Generation Plan, 2026-12-18T16:13:51Z
**Student said:** "yes"

**Done:** Code generation plan written with 7 steps (checkboxes): implement 3 functions, run tests, build index, CLI tests, check.py. Includes technical details on ChromaDB result structure and expected test output.

**Decision:** Code generation plan approved. Proceeding to code implementation.

## Code and Test Run, 2026-12-18T16:21:22Z
**Student said:** "yes"

**Done:** Implemented all three functions: split_into_rules() extracts 12 rules with RULE_ID_PATTERN, search() returns TOP_K passages with scores 0-1 from cosine similarity, found_rule_ids() filters hallucinated IDs. All tests pass (6 passed, 1 skipped). build_index.py ends with "Rules indexed: 12". CLI test shows FIN-001 cited for meal question, FIN-099 not cited (made-up). check.py shows 8/8 checks passed.

**Decision:** All code and tests complete. Ready for Finish stage.

## Finish, 2026-12-18T16:21:22Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 2: answers from the handbook\"."

**Done:** Updated guide-state.md and audit.md. Ready to stage files and check for keys.

**Decision:** Proceeding with git add, key check, and commit.
