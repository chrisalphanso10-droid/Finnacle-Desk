# Execution plan — Module 3a

## Files to change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool after the comment marking Module 3a.

**Why:** This is the MCP server that exposes tools to the AI. Adding the tool here makes it available to the desk (once the agent in Module 3b can call it).

**How:**
- Define an empty Pydantic input model `GetMyExpenseClaimsInput(BaseModel)` with no fields
- Define the tool function decorated with `@mcp.tool()`
- Write the docstring describing what it returns, the 8 fields and their formats, and that it takes no input
- Read asker_id using `asker_id_from(ctx)`
- Raise an error if no asker
- Log the call at INFO level
- Read `data/expense_claims.csv` using `csv.DictReader`
- Filter claims where `employee_id` matches the asker
- Sort by `submitted_on` descending (newest first)
- Return as JSON array, excluding the `decided_by` field

**Lines changed:** Add ~30 lines after line 54 (the Module 3a comment).

---

## Tests to write

**None.** The locked tests in `tests/test_module3a.py` cover all requirements:
- `test_the_tool_exists` — tool is registered with MCP server
- `test_an_employee_sees_only_their_own_claims` — E017 sees only EXP-0033
- `test_claims_come_newest_first` — E012's claims sorted correctly
- `test_each_claim_has_the_described_fields` — 8 fields present, dates formatted
- `test_the_tool_takes_no_inputs` — inputSchema has no properties
- `test_a_call_with_no_asker_is_refused` — error when no asker_id
- `test_an_unknown_employee_gets_no_claims` — E999 returns empty list

---

## Verification steps

After writing the code:

1. **Run unit tests:** `uv run pytest tests/test_module3a.py` — expect all 7 passed
2. **Test E017:** `uv run tools_check.py --as E017` — expect 1 claim (EXP-0033)
3. **Test E012:** `uv run tools_check.py --as E012` — expect 2 claims (EXP-0031, EXP-0027) newest first
4. **Full check:** `uv run check.py` — expect all PASS

---

## What I will NOT do

- Change `mcp_runtime.py`, `handler.py`, or any other module
- Modify the locked test file `tests/test_module3a.py`
- Change data files
- Build the agent that decides when to call this tool (that's Module 3b)
- Add extra test files (the locked tests are sufficient)
- Change the mcp version from 1.30.0

---

## Summary

One file changes, one tool added (~30 lines). The code reads CSV data, filters by employee ID from system metadata, sorts by date, and returns JSON. I'll verify by running the unit tests and calling the tool manually with `tools_check.py` as different employees.
