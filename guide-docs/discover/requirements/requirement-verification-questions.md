# Requirements Verification Questions - Module 1

## Question 1: Error Handling Scope
When a call to Gemini fails, should we retry on **all exceptions** or only specific ones (like network errors, 503 service unavailable)?

**Options:**
- A) Retry on all exceptions
- B) Retry only on specific exceptions (network errors, rate limits, 503)
- C) Retry on all exceptions except invalid API key or authentication errors
- D) Other (please describe)

**Recommended:** C - We should retry transient failures but not authentication problems, since retrying with a bad key wastes time.

[Answer]: Other: Any error from the call. Make at most 3 attempts in all, waiting 1 second and then 2 seconds between them

---

## Question 2: Response Text Handling
If Gemini's response has no text (empty or missing), should we return an empty string `""` or raise an error?

**Options:**
- A) Return an empty string `""`
- B) Raise GeminiAPIError
- C) Return a placeholder message like "(no response)"
- D) Other (please describe)

**Recommended:** A - The docstring says `reply: the answer's text ("" if there is none)`, so return empty string.

[Answer]:A

---

## Question 3: Duration Measurement
Should the `duration` field include only the final successful call, or the total time including all retry attempts?

**Options:**
- A) Total time including all retries
- B) Only the final successful call
- C) Average time across attempts
- D) Other (please describe)

**Recommended:** A - The docstring says "the seconds the call took, including any retries", so measure total time.

[Answer]:A

---

## Question 4: GeminiAPIError Message
When all 3 attempts fail, what message should the GeminiAPIError contain?

**Options:**
- A) The last exception's message
- B) A generic message like "Gemini API unavailable after 3 attempts"
- C) A detailed message with all attempt errors
- D) Other (please describe)

**Recommended:** B - The rules say "raise GeminiAPIError with a short message", and handler.py shows a generic friendly message anyway.

[Answer]:B

---

## Question 5: Token Count Validation
If Gemini returns a response but `usage_metadata` is missing or incomplete, should we raise an error or return zeros?

**Options:**
- A) Raise GeminiAPIError - token counts are required
- B) Return zeros for missing token counts
- C) Log a warning and return zeros
- D) Other (please describe)

**Recommended:** A - The rules say "Never estimate or invent them: LangSmith's cost comes from these numbers", so missing data is an error.

[Answer]: Other: Don't handle it specially. Read the token counts from usage_metadata, mapped as in the answer about token names.

---

## Assumptions

1. **Tenacity decorator placement:** The `@retry` decorator will be placed on an internal helper function, not directly on `call_gemini()`, to preserve the `@traceable` decorator and allow us to measure total duration including retries.

2. **API key validation:** We assume `.env` has a valid key; we won't check for empty or malformed keys beyond what `genai.Client()` does.

3. **Model availability:** We assume `MODEL_NAME = "gemini-3.5-flash-lite"` is correct and available.

4. **Response structure:** We assume Gemini's response object has `.text` and `.usage_metadata` attributes as shown in the test's `SimpleNamespace`.

5. **Config object:** The `GenerateContentConfig` is imported from `google.genai.types` as already imported in gemini_client.py.

