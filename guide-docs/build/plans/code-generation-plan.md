# Code generation plan — Module 3a

## Steps to add `get_my_expense_claims` tool

- [x] **Step 1:** Define the empty input model `GetMyExpenseClaimsInput(BaseModel)` with no fields (follows pattern of `SearchHandbookInput`).

- [x] **Step 2:** Define the tool function with `@mcp.tool()` decorator, taking only `ctx: Context` parameter.

- [x] **Step 3:** Write comprehensive docstring describing: what the tool returns, all 8 fields with their formats (dates as YYYY-MM-DD, amounts in rupees), and explicitly that it takes no input.

- [x] **Step 4:** Read asker_id using the existing `asker_id_from(ctx)` helper function.

- [x] **Step 5:** Check if asker_id is None — if so, raise `ValueError` with "No asker provided. This tool requires an authenticated employee context."

- [x] **Step 6:** Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`.

- [x] **Step 7:** Read `data/expense_claims.csv` using `csv.DictReader`, handle file-not-found with a clear error.

- [x] **Step 8:** Filter claims where `claim["employee_id"] == asker_id`, building a list.

- [x] **Step 9:** For each claim, build a dict with the 8 fields (excluding `decided_by`): claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on.

- [x] **Step 10:** Sort the filtered claims by `submitted_on` descending (newest first) using `sorted(claims, key=lambda c: c["submitted_on"], reverse=True)`.

- [x] **Step 11:** Return `json.dumps(sorted_claims, ensure_ascii=False)`.

---

## Why this design

**Empty Pydantic model:** Even though the tool takes no inputs, defining a Pydantic model documents this explicitly in the code and provides a place to add validation later if needed (though for now it's just an empty class).

**Reading asker from meta:** The request's `_meta` is set by `mcp_runtime.py` based on the authenticated session. Using `getattr()` with a default of `None` lets us detect missing asker and raise a clear error.

**Filtering in Python:** The CSV is small (6 claims in test data), so reading all claims and filtering in Python is simpler and more maintainable than trying to optimize with indexes or databases.

**Sorting by submitted_on:** The test expects `["EXP-0031", "EXP-0027"]` for E012. Looking at the CSV:
- EXP-0031: submitted_on = 2026-12-02
- EXP-0027: submitted_on = 2026-11-21

Sorting by `submitted_on` descending gives EXP-0031 first (newer submission date), matching the test expectation.

**Excluding decided_by:** The test `test_each_claim_has_the_described_fields` checks for exactly 8 fields. Including `decided_by` would make it 9 and fail the test. Also, internal approval metadata isn't relevant to the employee.

**JSON encoding:** Using `json.dumps(..., ensure_ascii=False)` follows the pattern of `search_handbook` and allows proper rendering of rupee symbols and unicode vendor names.

**Error handling:** Raising a clear error when the CSV is missing helps debugging. Returning `[]` for an unknown employee (like E999) is correct because "employee with no claims" is a valid state.
