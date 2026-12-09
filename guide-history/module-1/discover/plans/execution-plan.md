# Execution plan — Module 1

## Files to change

### 1. `gemini_client.py`
**What:** Replace the `raise NotImplementedError(...)` line in the body of `call_gemini()` with working code.

**Why:** This is the only piece missing from the system. Everything else already works: `handler.py` calls `call_gemini()` and shows the result, the tests verify every behavior, and the UI displays the response. Only the function body itself is empty.

**How:** 
- Measure the start time with `time.time()`.
- Define a nested function that calls `genai.Client(api_key=os.getenv("GEMINI_API_KEY")).models.generate_content()` with the correct arguments.
- Wrap that nested function with tenacity's `@retry` decorator: `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.
- Call the wrapped function inside a try/except block.
- On success, read `response.text` and `response.usage_metadata`, build the return dictionary.
- On failure after 3 attempts, raise `GeminiAPIError`.
- Measure the end time and calculate duration.

**Lines changed:** Approximately line 52 (the `raise NotImplementedError` line) becomes 15–20 lines of code.

---

## Tests to write

**None.** The locked tests in `tests/test_module1.py` already cover every requirement:
- `test_it_returns_the_answer` — checks the reply comes back
- `test_it_returns_the_real_token_counts` — checks token counts match `usage_metadata`
- `test_it_sends_the_question_and_the_instruction` — checks the right arguments go to Gemini
- `test_it_reports_how_long_the_call_took` — checks duration is a number ≥ 0
- `test_a_failure_is_retried` — checks one failure is retried
- `test_it_gives_up_after_three_attempts` — checks 3 failures raise `GeminiAPIError`
- `test_live_gemini_answers` — calls the real API (skipped unless `RUN_LIVE=1`)

If I wanted to add an extra test (say, for missing `usage_metadata`), I would create `tests/test_module1_extra.py` — but the prompt does not ask for this.

---

## Verification steps

After writing the code:

1. **Run the unit tests:** `uv run pytest tests/test_module1.py` — expect 6 passed, 1 skipped.
2. **Test through the CLI:** `uv run ask.py "What is FinnacleDesk?" --as E012` — expect a reply and positive token counts in the printed JSON.
3. **Run the full setup check:** `uv run check.py` — expect all lines to PASS, including the "Gemini API" check which makes a real call.
4. **Test through the chat endpoint:** Use `TestClient` (like `check.py` does) to POST to `/api/chat` with a message, confirm `reply`, `steps`, and `usage` are all present.

---

## What I will NOT do

- Change any file other than `gemini_client.py` (the prompt and checklist forbid it).
- Modify the `@traceable` line, the imports, `MODEL_NAME`, or `GeminiAPIError` (they are given).
- Add logging beyond what's already there (the logger is set up but the prompt doesn't ask me to log the call).
- Change the locked test file `tests/test_module1.py`.
- Build extra features like conversation history support, image handling, or streaming (those are for later modules).
- Write an extra test file (the locked tests are enough to prove correctness).

---

## Summary

One file changes, zero tests to write. The code is about 15–20 lines in `call_gemini()`: measure time, wrap the Gemini call in a retry decorator, read the response, return the dictionary. I'll verify by running the unit tests, `ask.py`, and `check.py`.
