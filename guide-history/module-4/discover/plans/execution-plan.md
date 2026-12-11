# Execution Plan: Module 4

## Files to change

**1. `claim_rules.py`** — Replace the `NotImplementedError` stub in `decide_claim()` with the full implementation.

## What will be built

**Step 1:** Parse and validate the expense date  
Convert `claim["expense_date"]` from string to `datetime.date`. If parsing fails, return manager review with empty checks.

**Step 2:** Build duplicate detection set  
Create a set of `(normalized_vendor, expense_date_as_date)` tuples from `earlier_claims`. Normalize vendors: uppercase, strip, collapse multiple spaces to single spaces with regex `\s+`.

**Step 3:** Check FIN-001 (meal limit by grade)  
Look up `claim["grade"]` in `rules["meal_limit"]`. If grade not found, record check as failed and prepare manager review. If amount over limit, record as failed and prepare manager review. If at or under limit, record as passed.

**Step 4:** Check FIN-003 (30-day deadline)  
Calculate days between expense date and `today`. If more than `rules["max_age_days"]`, record as failed and prepare refusal by FIN-003. Otherwise record as passed.

**Step 5:** Check FIN-008 (duplicate)  
Normalize the claim's vendor. Check if `(normalized_vendor, expense_date)` exists in the set built in Step 2. If found, record as failed and prepare refusal by FIN-008. Otherwise record as passed.

**Step 6:** Determine final decision  
Priority: duplicates (FIN-008) beat deadline (FIN-003) beat meal limit (FIN-001). If FIN-008 failed, refuse with FIN-008. Else if FIN-003 failed, refuse with FIN-003. Else if FIN-001 failed, manager review with empty decided_by. Else all passed, approve with AUTO-001.

**Step 7:** Return result dictionary  
Build and return `{"decision": str, "decided_by": str, "checks": list}`.

## Tests to run

1. `pytest tests/test_module4.py -v` — All 11 locked tests must pass
2. `pytest -v` — Full suite (Modules 1-4) must pass
3. `uv run check.py` — All 8 checks must pass
4. Manual: `uv run ask.py --receipt receipts/RC-14.png --as E012`, then file the claim → see "Approved automatically (AUTO-001)"

## What will not be done

- No changes to `claim_decision.py` (the caller is given and works)
- No changes to `tests/test_module4.py` (locked)
- No new database queries or file reading inside `decide_claim()`
- No AI calls inside `decide_claim()`
- No access to system clock inside `decide_claim()` (uses `today` argument)
