# Code Generation Plan - Module 1

## Implementation Steps

### Step 1: Create the retry-decorated helper function
- [x] Define `_make_gemini_call(message_text, system_instruction)` inside `call_gemini()`
- [x] Apply `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` decorator
- [x] Inside the helper: create client with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call `client.models.generate_content()` with:
  - `model=MODEL_NAME`
  - `contents=message_text`
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Return the response object

**Why:** The retry decorator needs to wrap the actual API call so it can catch exceptions and retry automatically. Tenacity's exponential backoff with these parameters gives us waits of 1 second (before attempt 2) and 2 seconds (before attempt 3) as required.

### Step 2: Measure total duration and call the helper
- [x] Record start time with `start_time = time.time()`
- [x] Wrap the helper call in a try-except block
- [x] In the try block: call `response = _make_gemini_call(message_text, system_instruction)`
- [x] In the except block: catch tenacity's `RetryError` and raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`
- [x] Calculate duration: `duration = time.time() - start_time`

**Why:** We measure time around the helper call (not inside it) so the duration includes all retry waits. When tenacity exhausts its retry attempts, it raises `RetryError`, which we catch and convert to our `GeminiAPIError`.

### Step 3: Extract reply text
- [x] Get reply text with `reply_text = getattr(response, "text", "")`
- [x] This handles missing `.text` attribute by returning empty string

**Why:** Using `getattr` with a default of `""` matches FR2's requirement to return empty string if text is missing, without raising an error.

### Step 4: Extract token counts from usage_metadata
- [x] Read `usage = response.usage_metadata`
- [x] Create token dict with mapping:
  - `"input_tokens": usage.prompt_token_count`
  - `"output_tokens": usage.candidates_token_count`
  - `"total_tokens": usage.total_token_count`

**Why:** The response's `usage_metadata` has Gemini's attribute names (`prompt_token_count`, etc.). We map them to the standard names (`input_tokens`, etc.) that LangSmith expects, as shown in the test.

### Step 5: Return the result dict
- [x] Return dict with three keys:
  - `"reply": reply_text`
  - `"usage_metadata": token_dict`
  - `"duration": duration`

**Why:** This matches the return format specified in FR2 and tested by the unit tests.

### Step 6: Verify the @traceable decorator is unchanged
- [x] Confirm the `@traceable` line above `call_gemini()` is exactly as it was

**Why:** Guardrail G3 requires preserving this decorator so LangSmith can track calls, tokens, and costs.

## Technical Notes

**Retry behavior:** Tenacity's `wait_exponential(multiplier=1, min=1, max=4)` produces waits of:
- After 1st failure: `max(1, min(1 * 2^0, 4))` = 1 second
- After 2nd failure: `max(1, min(1 * 2^1, 4))` = 2 seconds
This matches the student's requirement for "1 second and then 2 seconds" between attempts.

**Error propagation:** Any exception during `generate_content()` bubbles up through the helper, triggers tenacity's retry logic, and eventually becomes a `RetryError` if all 3 attempts fail.

**Token count access:** We read token counts directly from `usage_metadata` attributes without try-except or fallback values, per the student's answer to Question 5 ("Don't handle it specially").

