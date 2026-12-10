# Requirements questions — Module 3a

## Assumptions I am making (no answer needed)

1. **The tool name is exactly `get_my_expense_claims`** as shown in the tests and `tools_check.py`.

2. **Claims are read from `data/expense_claims.csv`** using Python's `csv.DictReader`, same pattern as the desk already uses for employees.

3. **"Newest first" means sorted by `submitted_on` date descending** (most recent submission date first), not by `expense_date`. The test expects E012's claims as `["EXP-0031", "EXP-0027"]`, and EXP-0031 was submitted on 2026-12-02 while EXP-0027 was submitted on 2026-11-21.

4. **An unknown employee (like E999) gets an empty list `[]`**, not an error. The test `test_an_unknown_employee_gets_no_claims` confirms this.

5. **Each claim dict has 8 fields:** claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on. The test `test_each_claim_has_the_described_fields` checks all of these.

6. **Amounts stay as strings** (like "4200") not converted to integers, to match how they're read from CSV.

7. **The tool declaration pattern follows `search_handbook`:** use `@mcp.tool()` decorator, function takes `ctx: Context` parameter, reads asker with `asker_id_from(ctx)` helper, returns JSON string.

8. **The empty Pydantic model** will be called something like `GetMyExpenseClaimsInput` with no fields, following the naming pattern of `SearchHandbookInput`.

---

## Questions

### Q1 — What should the error message say when there's no asker?

If `getattr(ctx.request_context.meta, "asker_id", None)` returns `None`, the tool should raise an error. What message?

- **A** *(recommended)* "No asker provided. This tool requires an authenticated employee context."
- **B** "Missing asker_id in request metadata."
- **C** "Unauthorized: cannot determine who is asking."
- **D** Other (please describe).

**Why I recommend A:** It's clear to both developers (debugging) and matches the test's check for "asker" in the error message (lowercase). It explains what's wrong and why.

[Answer]: B,"Missing asker_id in request metadata."

---

### Q2 — Should the tool log every call?

The `search_handbook` tool logs each call with `logger.info("search_handbook called by %s", asker_id_from(ctx))`. Should `get_my_expense_claims` do the same?

- **A** *(recommended)* Yes, log "get_my_expense_claims called by %s" at INFO level.
- **B** Yes, but log at DEBUG level only.
- **C** No, don't log claims access (privacy concern).
- **D** Other (please describe).

**Why I recommend A:** Audit trails matter for finance tools. Logging who accessed their claims (at INFO level) creates an audit record without exposing claim contents. It matches the existing pattern.

[Answer]:C," No, don't log claims access (privacy concern)."

---

### Q3 — What if the CSV file is missing or unreadable?

If `data/expense_claims.csv` doesn't exist or can't be read, should the tool:

- **A** *(recommended)* Raise an error with a clear message like "Cannot read expense claims data".
- **B** Return an empty list `[]`.
- **C** Let the FileNotFoundError or csv error propagate.
- **D** Other (please describe).

**Why I recommend A:** A missing data file is a system failure, not a valid "no claims" state. Raising an error signals that something needs fixing.

[Answer]:A,"Raise an error with a clear message like "Cannot read expense claims data."

---

### Q4 — Should decided_by be in the returned claims?

The CSV has a `decided_by` column (who approved/rejected the claim). Should it be included in the JSON returned to the AI?

- **A** Include it (9 fields total in returned claims).
- **B** *(recommended)* Exclude it (8 fields as the test expects: claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on).
- **C** Other (please describe).

**Why I recommend B:** The test `test_each_claim_has_the_described_fields` checks for exactly 8 fields and doesn't mention decided_by. The AI doesn't need internal approval metadata.

[Answer]:A,"Include it (9 fields total in returned claims)."

### Q5. How should the amounts be written? 
[Answer]: "As whole numbers, as they are in the file, with no ₹ sign."

### Q6 Should the tool take inputs, such as an employee ID or a date range? 
[Answer]: "No inputs at all. The tool reads who is asking from _meta and returns only that person's claims."