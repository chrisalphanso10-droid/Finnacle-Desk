# Requirements — Module 1

## Goal
Fill the body of `call_gemini(message_text, system_instruction)` so that FinnacleDesk can send each employee question to Google's Gemini API, receive the AI's answer with real token counts, retry when Gemini is temporarily unavailable, and report accurate token usage for cost tracking through LangSmith.

## Functional requirements

### FR1: Call Gemini and return the answer
`call_gemini()` creates a Gemini client using the API key from the environment variable `GEMINI_API_KEY`, sends the message text and system instruction to the model named in `MODEL_NAME`, and returns a dictionary with:
- `reply`: the answer text from `response.text` (or `""` if the response has no text),
- `usage_metadata`: a dictionary with `input_tokens`, `output_tokens`, and `total_tokens`, read from the response's `usage_metadata.prompt_token_count`, `usage_metadata.candidates_token_count`, and `usage_metadata.total_token_count` respectively (or all zeros if `usage_metadata` is `None`),
- `duration`: the number of seconds the call took (measured with `time.time()` before and after the entire function, including retries).

**Tested by:** `test_it_returns_the_answer`, `test_it_returns_the_real_token_counts`, `test_it_sends_the_question_and_the_instruction`, and `test_it_reports_how_long_the_call_took` in `tests/test_module1.py`. Also verified by running `uv run ask.py "What is FinnacleDesk?" --as E012` and confirming the response has a reply and usage with positive token counts.

### FR2: Retry on failure, then give up
If a call to `generate_content()` raises any exception, the function retries with exponential backoff. At most 3 attempts are made in total. The retry waits 1 second before the second attempt and up to 4 seconds before the third. If all 3 attempts fail, the function raises `GeminiAPIError` with a short message describing the problem.

**Tested by:** `test_a_failure_is_retried` (one failure, then success on the second attempt) and `test_it_gives_up_after_three_attempts` (three failures raise `GeminiAPIError`).

### FR3: Integrate with LangSmith tracing
The existing `@traceable` decorator above `call_gemini()` remains unchanged. It reads the `usage_metadata` dictionary from the returned value and sends token counts and cost to LangSmith for every call. The function body does nothing extra for tracing; it just returns the dictionary with the correct structure.

**Tested by:** Implicit in all tests (the `@traceable` line is given and must stay). Also verified by running `uv run check.py`, which calls `call_gemini()` and checks that it returns a reply and usage.

## Guardrails

### GR1: The API key never leaves `.env`
The function reads `GEMINI_API_KEY` from the environment with `os.getenv()`. The key is never logged, printed to stdout, written into any file, or included in exception messages. The existing `load_dotenv()` call at the top of the file loads the key into the environment; the function just reads it.

**How it's enforced:** The function passes `api_key=os.getenv("GEMINI_API_KEY")` directly to `genai.Client()` without storing it in a variable or logging it. The retry logic catches exceptions and raises `GeminiAPIError` with a short generic message, not the original exception message (which could contain sensitive data).

**Tested by:** At the Finish stage, `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files returns nothing (the patterns match typical Gemini and LangSmith API keys).

### GR2: Don't modify the given code
The imports, `MODEL_NAME`, `GeminiAPIError`, `load_dotenv()`, logger setup, and the `@traceable` line above `call_gemini()` all remain exactly as written. No other files in the project change (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`). Library versions in `pyproject.toml` stay as written.

**How it's enforced:** Only the body of `call_gemini()` (after the docstring, before the `raise NotImplementedError`) is replaced with working code.

**Tested by:** The checklist confirms only `gemini_client.py` changes. All tests in `tests/test_module1.py` pass, proving the function signature and return structure match what `handler.py` expects.

## How each requirement will be tested

| Requirement | Test method | Pass criterion |
|-------------|-------------|----------------|
| FR1 — Call and return | Unit tests with fake Gemini, `ask.py` with real API | Tests pass; `ask.py` prints a reply and positive token counts |
| FR2 — Retry and give up | Unit tests inject failures into fake client | `test_a_failure_is_retried` sees 2 calls; `test_it_gives_up_after_three_attempts` sees exactly 3 calls and raises `GeminiAPIError` |
| FR3 — LangSmith tracing | All tests, `check.py` | Tests pass (proving return structure is correct); `check.py` PASS for Gemini API |
| GR1 — Key stays in .env | Key check on staged files | `grep` command finds no key patterns in staged files |
| GR2 — Only function body changes | Visual inspection, tests | Only `gemini_client.py` modified; all tests pass, proving integration intact |

---

## Summary
This module delivers one function that talks to Gemini reliably (with retries), reports accurate token counts (never estimated), and keeps the API key secure (never logged or written). The retry logic uses tenacity's decorators as the rules specify. The function body is about 15–20 lines of straightforward code: measure time, wrap the call in a retry decorator, read the response, return the dictionary.
