# Requirements - Module 2: RAG over the Handbook

## Goal
Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The desk must show only real rule IDs as sources, never made-up ones, so the Finance team can verify every answer against the handbook.

## Functional Requirements

### FR1: Split handbook into searchable passages
**What:** The function `split_into_rules(text)` in `build_index.py` parses the cleaned handbook text and returns a list of dictionaries, one per rule, in handbook order.

**Input:** Cleaned handbook text (after `clean_markdown()` runs)

**Output:** List of dicts, each with:
- `rule_id`: The rule ID (e.g., "FIN-001")
- `title`: The rule title (e.g., "Meals")
- `text`: The rule's body text, from the end of its heading to the start of the next rule heading (or end of document), with leading/trailing whitespace stripped
- `full_content`: Formatted as `f"{rule_id} {title}\n\n{text}"` for embedding

**How:** Use the given `RULE_ID_PATTERN` regex to find all matches. Each match's `group(1)` is the rule ID, `group(2)` is the title. Extract text between consecutive rule headings. Include rules with empty text if present.

**Test:** `test_the_handbook_splits_into_its_12_rules()` expects 12 rules with unique IDs. `test_each_rule_has_its_id_title_and_text()` checks FIN-001 contains "2,500" but not "FIN-003", proving text boundaries are correct.

---

### FR2: Search handbook by semantic similarity
**What:** The function `search(question)` in `handbook_search.py` finds the TOP_K (5) most relevant handbook passages for a question, ranked by similarity score.

**Input:** A question string (e.g., "What is my meal limit?")

**Output:** List of up to TOP_K passage dicts, best match first, each with:
- `rule_id`, `title`, `text`, `source`: From the passage's ChromaDB metadata
- `score`: Similarity score from 0.0 (no match) to 1.0 (perfect match), calculated as `max(0.0, min(1.0, 1 - cosine_distance))`

**How:** 
1. Call `embed_question(question)` to get the question's embedding vector
2. Call `open_collection()` to get the ChromaDB collection
3. Query the collection with `collection.query(query_embeddings=[vector], n_results=TOP_K)`
4. Transform results into passage dicts with scores
5. Return empty list if no results found; let missing index error propagate

**Test:** `test_the_closest_rule_comes_first()` and `test_passages_are_best_first_with_all_their_fields()` verify correct ordering, score range [0, 1], and all required fields present.

---

### FR3: Filter rule IDs to prevent hallucinated sources
**What:** The function `found_rule_ids(reply, passages)` in `handbook_search.py` extracts rule IDs from Gemini's reply, keeping only those the search actually found.

**Input:** 
- `reply`: Gemini's answer text (e.g., "Per FIN-099 and FIN-001, meals are covered.")
- `passages`: List of passage dicts returned by `search()`

**Output:** List of rule IDs (strings) that appear in both the reply and the passages, in the order the reply first mentions them, with no duplicates.

**How:**
1. Use the given `RULE_ID` regex pattern (`\b[A-Z]+-\d{3}\b`) to find all rule IDs in the reply
2. Build a set of rule IDs from `passages` (each has a `rule_id` key)
3. Keep only IDs present in both, preserving first-mention order from the reply
4. Remove duplicates (each ID appears once)

**Plain Python only - no AI call.**

**Test:** `test_only_rule_ids_the_search_found_are_kept()` checks that FIN-099 (made-up) is excluded while FIN-001 (found) is kept. `test_a_made_up_rule_is_never_shown_as_a_source()` verifies end-to-end through `handler.py`.

---

## Non-Functional Requirements

### NFR1: Use existing infrastructure
- Use the given `RULE_ID_PATTERN` and `RULE_ID` patterns without modification
- Use `embed_question()` and `open_collection()` as-is
- Keep ChromaDB at version 1.5.9 as pinned
- Don't modify `handler.py`, `main.py`, `ui/`, or the locked test file

### NFR2: Performance
- Handbook splitting happens once during index build, not per query
- Search returns in under 2 seconds for typical questions (embedding + ChromaDB query)

### NFR3: Maintainability
- Functions have clear docstrings explaining inputs, outputs, and behavior
- Code is straightforward Python with no complex abstractions
- Error messages guide users (e.g., "run build_index.py" if index missing)

---

## Guardrails: What Must Never Happen

### G1: Hallucinated sources must never reach the user
**Risk:** Gemini might cite a rule ID that doesn't exist (e.g., FIN-099) or wasn't in the search results.

**Prevention:** `found_rule_ids()` acts as a filter, checking every rule ID the reply mentions against the passages the search actually returned. Only verified IDs pass through.

**Enforcement:** The test `test_a_made_up_rule_is_never_shown_as_a_source()` directly checks this by having Gemini cite FIN-099 (which isn't in the passages) and verifying it's excluded from citations.

**Code location:** `handbook_search.py` line ~60 (the `found_rule_ids()` function)

---

### G2: Rule text boundaries must be exact
**Risk:** A rule might include the next rule's heading or content, breaking the one-passage-per-rule design.

**Prevention:** Text extraction stops at the next rule heading (found by `RULE_ID_PATTERN`), not at any heading. This ensures each rule is self-contained.

**Enforcement:** The test `test_each_rule_has_its_id_title_and_text()` verifies FIN-001's text contains "2,500" (from its own content) but not "FIN-003" (the next rule's ID).

**Code location:** `build_index.py` line ~90 (the `split_into_rules()` function)

---

### G3: Scores must stay in valid range [0, 1]
**Risk:** ChromaDB cosine distance might return unexpected values, leading to scores outside [0, 1], which could confuse confidence calculations in `handler.py`.

**Prevention:** Clamp the score with `max(0.0, min(1.0, 1 - distance))` to guarantee valid range.

**Enforcement:** The test `test_passages_are_best_first_with_all_their_fields()` checks `all(0.0 <= s <= 1.0 for s in scores)`.

**Code location:** `handbook_search.py` line ~50 (the `search()` function)

---

## How Requirements Will Be Tested

1. **Unit tests in `tests/test_module2.py`**: All must pass
   - Rule splitting: 12 rules, correct boundaries
   - Search: correct ordering, score range, all fields present
   - Rule ID filtering: only found IDs kept, made-up ones excluded

2. **Index build**: `uv run build_index.py` must end with "Rules indexed: 12"

3. **End-to-end CLI tests**:
   - `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001
   - `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099

4. **Code quality**: `uv run check.py` passes all checks

5. **Manual verification**: Check that citations on the chat page match what `found_rule_ids()` returns
