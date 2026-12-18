# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send a question to Gemini AI and return the answer with accurate token counts. The function must handle transient failures with automatic retries and report costs for LangSmith tracking.

## Functional Requirements

### FR1: Call Gemini API
Call Gemini using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and `client.models.generate_content()` with:
- `model=MODEL_NAME` ("gemini-3.5-flash-lite")
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the model name, contents, and config are passed correctly.

### FR2: Return Answer and Token Counts
Return a dict with three keys:
- `reply`: the response text, or `""` if missing
- `usage_metadata`: a dict with `input_tokens`, `output_tokens`, `total_tokens` mapped from the response's `usage_metadata` attributes `prompt_token_count`, `candidates_token_count`, `total_token_count`
- `duration`: seconds the call took (float), including all retries

**Test:** `test_it_returns_the_answer` checks the reply text. `test_it_returns_the_real_token_counts` verifies the token counts are read from the response's `usage_metadata`, not invented. `test_it_reports_how_long_the_call_took` checks duration is a number ≥ 0.

### FR3: Retry Failed Calls
If a call raises any exception, retry with exponential backoff: make at most 3 attempts in all, waiting 1 second before the second attempt and 2 seconds before the third. Use tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.

**Test:** `test_a_failure_is_retried` verifies a single failure triggers one retry. `test_it_gives_up_after_three_attempts` confirms exactly 3 attempts are made before giving up.

### FR4: Raise GeminiAPIError After 3 Failures
If all 3 attempts fail, raise `GeminiAPIError` with the message "Gemini API unavailable after 3 attempts". The handler in `handler.py` converts this to a friendly reply for the user.

**Test:** `test_it_gives_up_after_three_attempts` verifies `GeminiAPIError` is raised after 3 failed attempts.

## Guardrails

### G1: API Key Security
The API key is read from `.env` via `os.getenv("GEMINI_API_KEY")` only. The key must never be printed, logged, or written to any file.

**Enforcement:** Code reads the key once per call using `os.getenv()`. No print, logger, or file write statements involve the key.

**Test:** Manual check at Finish stage runs `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files, expecting no output (no hardcoded keys).

### G2: Accurate Token Reporting
Token counts must be read from `response.usage_metadata` (the `prompt_token_count`, `candidates_token_count`, `total_token_count` attributes), never estimated or invented. LangSmith calculates costs from these numbers.

**Enforcement:** The code directly accesses `response.usage_metadata.prompt_token_count`, `candidates_token_count`, and `total_token_count` and returns them unchanged. No fallback to zero or placeholder values.

**Test:** `test_it_returns_the_real_token_counts` asserts the returned token counts match the response's `usage_metadata` exactly.

### G3: Preserve LangSmith Tracing
The `@traceable` decorator above `call_gemini()` must remain unchanged so LangSmith can track each call with its tokens and cost.

**Enforcement:** Do not modify or remove the existing `@traceable(run_type="llm", ...)` line. The retry logic is implemented in a helper function inside `call_gemini()`, not as a decorator on `call_gemini()` itself.

**Test:** Visual inspection of `gemini_client.py` confirms the `@traceable` line is unchanged. LangSmith traces appear when the desk runs (verified manually by student).

## Out of Scope
- Conversation history (Module 3)
- Image attachments (later module)
- Streaming responses
- Caching or rate limiting beyond the 3-attempt retry

## Testing Strategy
- **Unit tests:** `tests/test_module1.py` uses a fake Gemini client for fast, offline tests
- **Integration test:** `uv run ask.py "What is FinnacleDesk?" --as E012` calls the real Gemini API
- **System check:** `uv run check.py` validates the full desk including the chat endpoint

