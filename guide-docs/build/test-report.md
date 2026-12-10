# Test report — Module 3a

## Unit tests: `uv run pytest tests/test_module3a.py`

```
============================= test session starts =============================
collected 7 items                                                              
tests\test_module3a.py .......                                           [100%]
======================= 7 passed, 18 warnings in 28.49s =======================
```

**Result:** All 7 unit tests pass.

---

## Tools check E017: `uv run python tools_check.py --as E017`

```
Claims for E017: 1
[
  {
    "claim_id": "EXP-0033",
    "employee_id": "E017",
    "expense_date": "2026-12-07",
    "vendor": "The Bay Leaf",
    "category": "client_entertainment",
    "amount": "4200",
    "status": "pending",
    "submitted_on": "2026-12-08"
  }
]
```

**Result:** E017 sees only their own claim (EXP-0033), not any other employee's claims.

**Logs excerpt:**
```
2026-12-10 11:24:48,017 - finnacle_mcp_server.server - INFO - get_my_expense_claims called by E017
```

---

## Tools check E012: `uv run python tools_check.py --as E012`

```
Claims for E012: 2
[
  {
    "claim_id": "EXP-0031",
    "employee_id": "E012",
    "expense_date": "2026-12-02",
    "vendor": "Cafe Aroma",
    "category": "meal",
    "amount": "1840",
    "status": "approved",
    "submitted_on": "2026-12-02"
  },
  {
    "claim_id": "EXP-0027",
    "employee_id": "E012",
    "expense_date": "2026-11-20",
    "vendor": "Chai Point",
    "category": "meal",
    "amount": "420",
    "status": "approved",
    "submitted_on": "2026-11-21"
  }
]
```

**Result:** 
- E012 sees only their own claims (EXP-0031, EXP-0027)
- Claims are sorted newest first by submission date (EXP-0031 submitted 2026-12-02, EXP-0027 submitted 2026-11-21)
- Each claim has exactly 8 fields (decided_by excluded)
- Dates are in YYYY-MM-DD format, amounts are strings

**Logs excerpt:**
```
2026-12-10 11:25:02,618 - finnacle_mcp_server.server - INFO - get_my_expense_claims called by E012
```

---

## Setup check: `uv run python check.py`

```
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Result:** All 8 checks pass.

---

## Summary

All verification steps pass:
- **Unit tests:** 7/7 passed
- **E017 manual test:** Shows only EXP-0033 (their own claim)
- **E012 manual test:** Shows EXP-0031 and EXP-0027 (their own claims) in correct order
- **Setup check:** 8/8 checks passed

**Key achievement:** The security model works as designed. The tool accepts zero inputs, so the AI model has no way to request another employee's claims. The asker's identity comes from system metadata (`_meta.asker_id`), which the desk sets based on the authenticated session, not from AI-generated tool arguments.

**How it works in plain words:**
1. When someone asks "show me my expense claims," the desk will eventually (in Module 3b) decide to call this tool
2. The desk sends the request with `asker_id="E012"` in the metadata (never as a tool argument)
3. The tool reads the asker from metadata, filters the CSV to that employee's claims, and returns them newest first
4. Even if the AI tried to write `{"employee_id": "E016"}` as a tool argument, it couldn't — the tool accepts no inputs

**Audit trail:** Every call is logged: "get_my_expense_claims called by E012". This creates accountability without exposing claim contents in the logs.
