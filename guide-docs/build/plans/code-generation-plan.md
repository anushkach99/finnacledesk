# Code Generation Plan - Module 2

## Implementation Steps

### Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] For each match, extract `rule_id` from `match.group(1)` and `title` from `match.group(2)`
- [x] Calculate text boundaries: from `match.end()` to next match's `match.start()` (or end of text for last rule)
- [x] Extract and strip the text for each rule
- [x] Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with keys: `rule_id`, `title`, `text`, `full_content`

**Why this order:** We need all matches first to know where each rule's text ends (at the next rule's start).

---

### Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the query vector
- [x] Call `open_collection()` to get the ChromaDB collection
- [x] Query collection with `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- [x] Check if results are empty; if so, return empty list
- [x] Extract the first (and only) result lists: `ids[0]`, `distances[0]`, `metadatas[0]`
- [x] For each result, build a passage dict combining metadata fields with calculated score
- [x] Calculate score as `max(0.0, min(1.0, 1.0 - distance))` to clamp to [0, 1]
- [x] Return list of passage dicts

**Why this order:** Get the vector first, then query, then transform results into the expected format.

---

### Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs from Gemini's reply
- [x] Build a set of found IDs: `{p["rule_id"] for p in passages}`
- [x] Initialize empty result list and a seen set for deduplication
- [x] Iterate through extracted IDs in reply order
- [x] For each ID, check if it's in the found set AND not already seen
- [x] If both conditions pass, add to result and mark as seen
- [x] Return the result list

**Why this order:** Extract all mentions first, then filter against what search found, preserving reply order.

---

### Step 4: Run all tests
- [x] Run `uv run pytest tests/test_module2.py -v` to verify all tests pass
- [x] Check that the live test is skipped (needs RUN_LIVE=1)
- [x] Quote the summary line showing passed count

---

### Step 5: Build the index
- [x] Run `uv run build_index.py` to build the full index
- [x] Verify it ends with "Rules indexed: 12"
- [x] Check that `chroma_data/` directory is created

---

### Step 6: Test through CLI
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify FIN-001 appears in the citations
- [x] Verify only rules mentioned in the reply appear as citations
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify FIN-099 does NOT appear in citations (made-up rule)

---

### Step 7: Run code quality checks
- [x] Run `uv run check.py` to verify formatting and linting
- [x] Quote the output showing all checks pass

---

## Technical Implementation Details

### For `split_into_rules()`:
- Use `finditer()` instead of `findall()` to get match positions
- Convert matches to a list to allow indexing for calculating boundaries
- Handle the last rule specially (text extends to end of document)
- Strip whitespace but preserve internal formatting (line breaks, etc.)

### For `search()`:
- ChromaDB query returns `{"ids": [[...]], "distances": [[...]], "metadatas": [[...]]}`
- The outer list has one element per query; we pass one query so we use `[0]` to get the inner list
- Parallel lists mean `ids[0][i]`, `distances[0][i]`, `metadatas[0][i]` describe the same passage
- The metadata dict already has `rule_id`, `title`, `text`, `source` from when we built the index

### For `found_rule_ids()`:
- `findall()` returns all matches in order, which is exactly what we need
- Using a set for `found_ids` makes the membership check O(1)
- Using a set for `seen` prevents duplicates while preserving first-mention order
- No need to handle case sensitivity; Gemini returns uppercase and pattern matches uppercase only

---

## Expected Test Output

After Step 4, we expect:
```
===== test session starts =====
...
tests/test_module2.py::test_the_handbook_splits_into_its_12_rules PASSED
tests/test_module2.py::test_each_rule_has_its_id_title_and_text PASSED
tests/test_module2.py::test_the_closest_rule_comes_first PASSED
tests/test_module2.py::test_passages_are_best_first_with_all_their_fields PASSED
tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept PASSED
tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source PASSED
tests/test_module2.py::test_live_the_meal_question_finds_fin_001 SKIPPED
===== 6 passed, 1 skipped in X.XXs =====
```

After Step 5, the last lines should be:
```
✓ Index building complete!
  - Handbook: handbook\finance-policy.md
  - Index: chroma_data/
  - Rules indexed: 12
```
