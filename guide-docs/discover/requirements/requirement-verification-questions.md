# Requirements questions — Module 1

## Assumptions I am making (no answer needed)

1. **Only `gemini_client.py` changes.** The prompt says so, the checklist confirms it, and the tests only patch `genai.Client` there. I will not touch any other file.
2. **`@traceable` stays exactly as written.** I will not move, copy, or re-apply it.
3. **Retry wraps the whole `generate_content` call**, not the client construction. The client is cheap to build; the network call is what can fail.
4. **The `wait_exponential` waits are real time** in production but the tests use a fake Gemini that never actually sleeps — that's fine because tenacity honours the monkeypatched exceptions without real waiting in tests (tenacity waits before the *next* attempt, and the fake client raises synchronously; in a test the sleep still fires). If the retry tests run slowly, that is normal.
5. **`duration`** is wall-clock seconds for the whole function, including any retry waits, measured with `time.time()` (already imported).
6. **`reply`** falls back to `""` if `response.text` is `None` or missing, as the docstring says.

---

## Questions

### Q1 — What should happen if `usage_metadata` is `None`?

Gemini sometimes returns `None` for `usage_metadata` on certain error paths. The docstring says to read the counts from it, but doesn't say what to do if it's absent.

- **A** Default all three counts to `0` and return normally.
- **B** *(recommended)* Default all three counts to `0` and log a warning, then return normally.
- **C** Raise `GeminiAPIError` immediately (treat it like a failed call).
- **D** Let it propagate as an `AttributeError` (crash loudly).
- **Other** *(please describe)*

**Why I recommend B:** A missing metadata block usually means the call technically succeeded but Gemini didn't charge (e.g. safety-filtered responses). Logging tells us it happened without breaking the desk.

[Answer]:A,"Don't handle it specially. Read the token counts from usage_metadata, mapped as in the answer about token names."

---

### Q2 — Should retries catch *all* exceptions, or only specific ones?

The rule says "try again when Gemini is busy." Gemini's SDK can raise `google.api_core.exceptions.ResourceExhausted` for quota errors, `google.api_core.exceptions.ServiceUnavailable` for 503s, and plain `Exception` for unexpected problems.

- **A** *(recommended)* Catch all `Exception` subclasses on retry (matches what the tests use: plain `RuntimeError("503 ...")`).
- **B** Catch only `google.api_core` exceptions (more precise, but the tests use `RuntimeError` and would then fail).
- **C** Catch only the exception classes listed in the `google-genai` SDK docs.
- **D** Other (please describe).

**Why I recommend A:** The locked tests inject a plain `RuntimeError`, so only catching SDK-specific exceptions would break them. Catching `Exception` is also the safer default for a service desk.

[Answer]:A,"Any error from the call. Make at most 3 attempts in all, waiting 1 second and then 2 seconds between them." 

---

### Q3 — Is there anything about the `MODEL_NAME` ("gemini-3.5-flash-lite") I should know?

The name in the file is `"gemini-3.5-flash-lite"`. Current public Gemini model names use the pattern `"gemini-2.0-flash-lite"` or `"gemini-1.5-flash"`. If the name in the file is a placeholder that your instructor set intentionally, the live test will fail with a 404 — but the unit tests (which use a fake client) will still pass.

- **A** *(recommended)* Leave `MODEL_NAME` exactly as it is (it's locked and the unit tests only need the string to match).
- **B** Change it to the correct live model name.
- **C** Other (please describe).

**Why I recommend A:** The rules say "keep the library versions in `pyproject.toml` as they are" and the given section says `MODEL_NAME` is given. I should not change it unless you tell me to.

[Answer]:A,"Leave `MODEL_NAME` exactly as it is (it's locked and the unit tests only need the string to match)."

### Q4 -  Should each retry be logged?

[Answer]: "No extra logging. The @traceable line already traces each call, and nothing logs the key or the settings."