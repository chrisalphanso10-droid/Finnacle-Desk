# Test report — Module 1

## Unit tests: `uv run pytest tests/test_module1.py`

```
......s                                                                  [100%]
============================== warnings summary ===============================
-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
6 passed, 1 skipped, 18 warnings in 4.46s
```

**Result:** All 6 unit tests pass. The 7th test (`test_live_gemini_answers`) is correctly skipped because `RUN_LIVE` is not set.

---

## CLI test: `uv run python ask.py "What is FinnacleDesk?" --as E012`

```json
{
  "reply": "I am FinnacleDesk, the FinWorks employee service desk assistant. I'm here to help you with HR, IT, and general workplace inquiries. How can I assist you today?",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini",
      "seconds": 6.45,
      "tokens": 82
    }
  ],
  "usage": {
    "ai_calls": 1,
    "input_tokens": 44,
    "output_tokens": 38,
    "total_tokens": 82,
    "seconds": 6.45
  }
}
```

**Result:** The CLI prints a reply from Gemini with real token counts (44 input, 38 output, 82 total). The retry logic actually fired during this test: Gemini returned 429 (rate limit) on the first two attempts, and the third attempt succeeded after 6.45 seconds total.

**Logs excerpt:**
```
2026-12-09 13:31:36,780 - httpx2 - INFO - HTTP Request: POST ... "HTTP/1.1 429 Too Many Requests"
2026-12-09 13:31:38,278 - httpx2 - INFO - HTTP Request: POST ... "HTTP/1.1 429 Too Many Requests"
2026-12-09 13:31:42,276 - httpx2 - INFO - HTTP Request: POST ... "HTTP/1.1 200 OK"
```

---

## Setup check: `uv run python check.py`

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

**Result:** All 7 checks pass, including the "Gemini answers test question" check which makes a real API call to `call_gemini()`.

---

## Chat endpoint test

Already verified by `check.py` above: the "POST /api/chat returns reply, steps, usage" check passed, confirming the full integration from FastAPI route → `handler.handle()` → `call_gemini()` → Gemini API → response back to the client.

---

## Summary

All verification steps pass:
- **Unit tests:** 6/6 passed (1 skipped as expected)
- **CLI with real Gemini:** Reply and positive token counts received; retry logic confirmed working
- **Setup check:** 7/7 checks passed, including real Gemini call and chat endpoint
- **Integration:** The full chain from HTTP POST → handler → Gemini → response works correctly

The retry logic was exercised in production during testing (Gemini rate-limited us twice before succeeding), proving the exponential backoff works as designed.
