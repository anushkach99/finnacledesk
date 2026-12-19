# Execution Plan - Module 2

## Overview
Implement three functions to enable retrieval-augmented generation (RAG) over the Finance handbook. This plan focuses solely on the three required functions; all infrastructure (embedding, ChromaDB, handler) is already in place.

## Files to Change

### 1. `build_index.py` - Split handbook into rules
**Function:** `split_into_rules(text)` (line ~90)

**Current state:** Raises `NotImplementedError`

**Changes:**
- Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings with their positions
- For each match, extract `rule_id` from group(1) and `title` from group(2)
- Extract text between this match's end position and the next match's start position (or end of text)
- Strip whitespace from text
- Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with `rule_id`, `title`, `text`, `full_content`

**Why:** The handbook has a predictable structure where each rule starts with a level-3 heading that matches the pattern. By finding all matches and extracting text between consecutive headings, we create clean boundaries for each rule.

---

### 2. `handbook_search.py` - Search by semantic similarity
**Function:** `search(question)` (line ~50)

**Current state:** Raises `NotImplementedError`

**Changes:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the ChromaDB collection
- Query with `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- Extract results from the query response (ids, distances, metadatas are parallel lists)
- For each result, build a passage dict with metadata fields plus calculated score
- Calculate score as `max(0.0, min(1.0, 1.0 - distance))` to clamp to [0, 1]
- Return list of passage dicts

**Why:** ChromaDB's query method returns parallel lists of IDs, distances, and metadata. We transform these into passage dicts with scores, making them easy for `handler.py` to use. Clamping ensures scores stay in [0, 1] as promised.

---

### 3. `handbook_search.py` - Filter rule IDs
**Function:** `found_rule_ids(reply, passages)` (line ~60)

**Current state:** Raises `NotImplementedError`

**Changes:**
- Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- Build a set of rule IDs from passages: `{p["rule_id"] for p in passages}`
- Keep only IDs that appear in both the reply and the passages
- Preserve order from the reply (first mention)
- Remove duplicates (use a seen set while building the result list)
- Return the filtered list

**Why:** This is a simple filter that cross-checks Gemini's citations against what the search actually found. It's pure Python with no AI call, making it fast and predictable. Using `findall` preserves the order IDs appear in the reply.

---

## Tests to Verify

### Existing tests in `tests/test_module2.py`
All tests must pass:
- `test_the_handbook_splits_into_its_12_rules()` - Verifies 12 rules with unique IDs
- `test_each_rule_has_its_id_title_and_text()` - Checks FIN-001 boundaries
- `test_the_closest_rule_comes_first()` - Verifies FIN-003 ranks first with fake embedder
- `test_passages_are_best_first_with_all_their_fields()` - Checks ordering and score range
- `test_only_rule_ids_the_search_found_are_kept()` - Filters FIN-099 (made-up)
- `test_a_made_up_rule_is_never_shown_as_a_source()` - End-to-end check through handler
- `test_live_the_meal_question_finds_fin_001()` - Skipped unless RUN_LIVE=1

### Manual verification
- `uv run build_index.py` ends with "Rules indexed: 12"
- `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001
- `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no FIN-099 citation
- `uv run check.py` passes all checks

---

## What Will NOT Be Done

### Out of scope for this module:
- **No changes to Module 1 code:** `handler.py`, `main.py`, `gemini_client.py`, `ui/` remain unchanged
- **No changes to infrastructure:** The download, cleaning, embedding, and ChromaDB storage in `build_index.py` are given and work as-is
- **No changes to helper functions:** `open_collection()` and `embed_question()` in `handbook_search.py` are given
- **No changes to tests:** `tests/test_module2.py` is locked
- **No new features:** Only the three required functions are implemented
- **No optimization:** The straightforward implementation is sufficient; no caching, batching, or performance tuning
- **No error handling beyond basics:** Let ChromaDB and Gemini errors propagate naturally (e.g., missing index, API failures)

### Why this scope:
The module focuses on understanding RAG mechanics: splitting documents, semantic search, and filtering hallucinated citations. The infrastructure already works, so we only fill in the three core pieces.

---

## Order of Implementation

1. **First:** `split_into_rules()` - Foundation for everything else; needed to build the index
2. **Second:** `search()` - Core retrieval logic
3. **Third:** `found_rule_ids()` - Final filter to prevent hallucinations

This order matches the data flow: split → index → search → filter. Each function can be tested independently before moving to the next.

---

## Technical Notes

**Why ChromaDB cosine metric:** Cosine similarity measures the angle between vectors, not their magnitude. This means "FIN-001: meals up to ₹2500" and "What is my meal limit?" can match well even if one is longer, because they point in similar semantic directions.

**Why TOP_K = 5:** Gives Gemini enough context to answer most questions without overwhelming it with too many passages. Five rules is about 500-1000 tokens of context.

**Why filter after Gemini responds:** Gemini is better at understanding which rules are relevant than any keyword matching we could do beforehand. We let it cite rules, then verify those citations are real. This is simpler and more reliable than trying to guess which citations are valid before seeing the reply.
