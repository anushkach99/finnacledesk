# Test Report - Module 1

## Unit Tests
**Command:** `uv run pytest tests/test_module1.py`

**Result:**
```
......s                                                                  [100%]
6 passed, 1 skipped in 4.44s
```

**Analysis:** All 6 unit tests passed. The 7th test (`test_live_gemini_answers`) was skipped as expected (it only runs with RUN_LIVE=1). The tests verify:
- Reply text extraction
- Token count mapping (input, output, total)
- API call parameters (model, contents, config)
- Duration measurement
- Retry on failure
- 3-attempt limit with GeminiAPIError

## Integration Test - ask.py
**Command:** `uv run ask.py "What is FinnacleDesk?" --as E012`

**Result:**
```json
{
  "reply": "I am FinnacleDesk, the FinWorks employee service desk assistant. I'm here to help you with HR, IT, and internal support inquiries. How can I assist you today?",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini",
      "seconds": 2.3,
      "tokens": 82
    }
  ],
  "usage": {
    "ai_calls": 1,
    "input_tokens": 44,
    "output_tokens": 38,
    "total_tokens": 82,
    "seconds": 2.3
  }
}
```

**Analysis:** ✓ Prints a reply from Gemini. ✓ Token counts show real values > 0 (input: 44, output: 38, total: 82). ✓ Duration is 2.3 seconds.

## System Check
**Command:** `uv run check.py`

**Result:**
```
============================================================
FinnacleDesk Module 1 - Setup Verification
============================================================

PASS: All .env settings have values

PASS: GET / returns the chat page

PASS: GET /api/employees returns staff list

PASS: POST /api/chat returns reply, steps, usage

PASS: Gemini answers test question

PASS: LangSmith tracing is configured

PASS: handle() returns a reply

============================================================

Results: 7/7 checks passed

✓ All checks passed! FinnacleDesk is ready to use.
```

**Analysis:** All 7 system checks passed, including environment settings, all endpoints, Gemini API connection, LangSmith tracing, and handler function.

## Chat Endpoint Test
**Command:** TestClient POST to `/api/chat`

**Result:**
```json
{
  "reply": "Hello! I am FinnacleDesk, the FinWorks employee service desk assistant. \n\nI can help you with:\n* HR and payroll inquiries\n* IT and software support\n* Facilities and workplace requests\n* Company policy information\n\nHow can I assist you today?",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini",
      "seconds": 1.22,
      "tokens": 101
    }
  ],
  "usage": {
    "ai_calls": 1,
    "input_tokens": 46,
    "output_tokens": 55,
    "total_tokens": 101,
    "seconds": 1.22
  }
}
```

**Analysis:** ✓ Chat endpoint returns reply, steps array, and usage with accurate token counts (46 input, 55 output, 101 total).

## Summary
All requirements met:
- **FR1:** Gemini API called with correct parameters
- **FR2:** Returns reply, accurate token counts, and duration
- **FR3:** Retry logic with exponential backoff (verified by unit tests)
- **FR4:** Raises GeminiAPIError after 3 failures (verified by unit tests)
- **G1:** API key read from .env only
- **G2:** Token counts read from response.usage_metadata
- **G3:** @traceable decorator preserved

