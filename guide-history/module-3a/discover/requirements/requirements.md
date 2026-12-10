# Requirements — Module 3a

## Goal
Add a tool to the MCP server that returns an employee's own expense claims, with strict access control: an employee must never see someone else's claims, no matter how the question is worded. This is the first tool for private data, so the security pattern here (asker from system metadata, never from AI arguments) becomes the model for all future private-data tools.

## Functional requirements

### FR1: Return only the asker's claims, newest first
`get_my_expense_claims` reads which employee is asking from `ctx.request_context.meta.asker_id` (set by the desk, never by the AI model), filters `data/expense_claims.csv` to that employee's claims, sorts by `submitted_on` date descending (newest first), and returns them as a JSON array of objects.

Each claim object has 8 fields (from the CSV, excluding `decided_by`): `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `submitted_on`. Dates are in YYYY-MM-DD format, amounts are strings in rupees.

**Tested by:** `test_an_employee_sees_only_their_own_claims` (E017 sees only EXP-0033), `test_claims_come_newest_first` (E012's claims in submission order: EXP-0031, EXP-0027), `test_each_claim_has_the_described_fields` (8 fields present, dates formatted correctly).

### FR2: The tool accepts zero inputs
The tool is declared with an empty Pydantic input model (no fields), so the AI model has no way to specify whose claims to fetch. The function signature takes only `ctx: Context`. This prevents the AI from requesting another employee's claims.

**Tested by:** `test_the_tool_takes_no_inputs` — the tool's `inputSchema` has no properties.

### FR3: Fail when no asker is provided
If `ctx.request_context.meta` has no `asker_id`, the tool raises an error with a message containing the word "asker" (case-insensitive). This catches calls made without proper authentication context.

**Tested by:** `test_a_call_with_no_asker_is_refused` — calling the tool without meta returns `isError=True` with "asker" in the error message.

### FR4: Handle unknown employees gracefully
If the asker ID doesn't match any employee in the claims data (e.g., E999), return an empty list `[]` rather than raising an error. This is a valid state: a new employee with no claims yet.

**Tested by:** `test_an_unknown_employee_gets_no_claims`.

## Guardrails

### GR1: Asker identity comes from system metadata only
The desk (via `mcp_runtime.py`) sets `asker_id` in the request's `_meta` based on the authenticated session. The tool reads it with `getattr(ctx.request_context.meta, "asker_id", None)` and never accepts it as a function parameter or tool input. The AI model writes tool arguments, so this prevents it from impersonating other employees.

**How it's enforced:** The tool function takes no inputs beyond `ctx: Context`. A Pydantic model with no fields validates the (empty) arguments.

**Tested by:** `test_the_tool_takes_no_inputs` confirms the model can't pass an employee ID; `test_an_employee_sees_only_their_own_claims` confirms filtering works.

### GR2: Log access for audit
Every call to `get_my_expense_claims` logs "get_my_expense_claims called by {asker_id}" at INFO level to standard error. This creates an audit trail of who accessed their claims without exposing claim contents.

**How it's enforced:** Use `logger.info()` following the pattern of `search_handbook`.

**Tested by:** Manual verification (logs go to stderr, tests don't check them).

### GR3: Output to stderr only
The MCP server communicates with the desk over stdout using JSON-RPC. Any output to stdout breaks the protocol. All logging uses `logger` (which writes to stderr by default), never `print()`.

**How it's enforced:** Follow the existing pattern in `server.py` — only tool return values go to stdout (via the MCP framework).

**Tested by:** All tests pass (they would fail if stdout is corrupted).

### GR4: Don't modify given code
`mcp_runtime.py`, the test file, `data/` files, and other modules remain unchanged. Only `finnacle_mcp_server/server.py` gains the new tool (approximately 30 lines). The `mcp` version stays at 1.30.0.

**How it's enforced:** Only add code after the comment "Module 3a: add the get_my_expense_claims tool below this line."

**Tested by:** All tests pass with unchanged infrastructure.

## How each requirement will be tested

| Requirement | Test method | Pass criterion |
|-------------|-------------|----------------|
| FR1 — Return asker's claims, newest first | Unit tests with real MCP server | E017 gets only EXP-0033; E012 gets EXP-0031, EXP-0027 in that order |
| FR2 — Zero inputs | Test inspects tool's inputSchema | No properties in schema |
| FR3 — Fail without asker | Test calls tool without meta | Returns error with "asker" in message |
| FR4 — Unknown employee | Test calls with E999 | Returns `[]` |
| GR1 — Asker from system | Tests pass without employee param | E017 can't see E012's claims |
| GR2 — Audit logging | Manual verification | Logs show "called by E017" etc. |
| GR3 — Stderr only | All tests pass | MCP protocol not corrupted |
| GR4 — Only server.py changes | Tests run with unchanged runtime | All 7 tests pass |

## Verification steps (success criteria)

1. `uv run pytest tests/test_module3a.py` — all passed
2. `uv run tools_check.py --as E017` — shows EXP-0033 only
3. `uv run tools_check.py --as E012` — shows EXP-0031 and EXP-0027 only
4. `uv run check.py` — all checks PASS

---

## Summary
This module delivers one MCP tool (about 30 lines) that demonstrates the security pattern for private data: the AI model writes tool arguments, so tools for private data must accept zero identifying inputs and read who-is-asking from system metadata. The tool filters CSV data, sorts by date, and returns JSON. The key insight for a finance team: even if the AI tries to ask "show me Rohan's claims," it has no way to pass "Rohan" or "E012" to the tool.
