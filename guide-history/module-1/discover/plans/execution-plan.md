# Execution Plan - Module 1

## Summary
Fill the body of `call_gemini()` in `gemini_client.py` with retry logic and accurate token reporting. No other application files change.

## Files to Modify

### 1. `gemini_client.py`
**Change:** Implement the body of `call_gemini(message_text, system_instruction)`

**What it does:**
- Creates a helper function `_make_gemini_call()` that wraps the actual API call
- Applies tenacity's `@retry` decorator to the helper with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- Measures total duration including retries using `time.time()` before and after
- Calls the helper function, catches retry exhaustion, and raises `GeminiAPIError`
- Returns a dict with `reply`, `usage_metadata`, and `duration`

**Why a helper function:**
The retry decorator needs to be on the actual API call so it can catch exceptions and retry. We can't put it directly on `call_gemini()` because we need to measure total time and keep the `@traceable` decorator working properly.

## Tests to Write
No new test files needed. The existing `tests/test_module1.py` covers all requirements:
- `test_it_returns_the_answer` - verifies reply text
- `test_it_returns_the_real_token_counts` - checks token mapping
- `test_it_sends_the_question_and_the_instruction` - validates API call parameters
- `test_it_reports_how_long_the_call_took` - checks duration field
- `test_a_failure_is_retried` - confirms retry on failure
- `test_it_gives_up_after_three_attempts` - validates 3-attempt limit and error raising
- `test_live_gemini_answers` - integration test with real API (skipped by default)

## What We Will Not Do
- Change any given files: `main.py`, `handler.py`, `ask.py`, `check.py`, `ui/`, or `tests/test_module1.py`
- Add conversation history handling (Module 3)
- Handle images (later module)
- Add custom error types beyond `GeminiAPIError`
- Implement streaming or caching
- Validate API key format or check for empty keys beyond what `genai.Client()` does

## Verification Steps
After implementation:
1. Run `uv run pytest tests/test_module1.py` - all tests pass (live test skipped)
2. Run `uv run ask.py "What is FinnacleDesk?" --as E012` - prints reply with token counts > 0
3. Run `uv run check.py` - all 7 checks PASS
4. Manual check: POST to `/api/chat` endpoint returns reply, steps, and usage

