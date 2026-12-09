# Code generation plan — Module 1

## Steps to complete `call_gemini()` in `gemini_client.py`

- [x] **Step 1:** Record the start time using `time.time()` at the very beginning of the function.

- [x] **Step 2:** Define a nested function `_call_with_retry()` that creates the Gemini client and calls `generate_content()`. This function will be wrapped by the retry decorator, so each retry builds a fresh client and makes a fresh call. The function:
  - Creates `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
  - Calls `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
  - Returns the response object

- [x] **Step 3:** Apply tenacity's `@retry` decorator to the nested function with:
  - `stop=stop_after_attempt(3)` — at most 3 attempts total
  - `wait=wait_exponential(multiplier=1, min=1, max=4)` — wait 1s before retry 1, up to 4s before retry 2
  - `reraise=True` — after 3 failures, let the last exception propagate

- [x] **Step 4:** Wrap the call to the decorated nested function in a try/except block:
  - **On success:** extract `response.text` (default to `""` if `None`), extract `response.usage_metadata` (handle the case where it's `None` by logging a warning and defaulting all counts to 0), build the return dictionary.
  - **On failure (any `Exception`):** raise `GeminiAPIError` with a short message like "Gemini API unavailable after 3 attempts".

- [x] **Step 5:** Record the end time, calculate `duration = end_time - start_time`.

- [x] **Step 6:** Return the dictionary with keys `reply`, `usage_metadata` (itself a dict with `input_tokens`, `output_tokens`, `total_tokens`), and `duration`.

---

## Why this design

**Nested function for retry:** Tenacity's `@retry` decorator works best on a function. By defining `_call_with_retry()` inside `call_gemini()`, I can keep the timing and exception handling at the outer level while the retry logic wraps just the network call.

**Fresh client on each retry:** Building the client inside the nested function means each retry gets a new connection. This is safer than reusing a client that might be in a bad state.

**Catch all exceptions:** The locked tests inject a plain `RuntimeError`, not a Gemini-specific exception. Catching `Exception` ensures the retry logic and final `GeminiAPIError` work for any failure.

**Default missing `usage_metadata` to zeros:** Gemini sometimes returns `None` for metadata (e.g., on safety-filtered responses). Defaulting to 0 keeps the return structure consistent and prevents crashes, while logging a warning makes the issue visible.

**Measure time outside the try/except:** The start time is recorded before anything can fail, and the end time after the entire try/except block, so `duration` includes all retries and waits.
