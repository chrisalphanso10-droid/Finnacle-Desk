# Audit Trail — FinnacleDesk Module 3a

## Start, 2026-12-10T05:33:08Z
**Student said:**
```
<role>
Act as a careful Python engineer pairing with me. I am a student learning how AI agents use tools, so explain your choices in plain words as you go.
</role>

<context>
FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. Modules 1 and 2 already work: the desk answers Finance rule questions from the handbook and cites the rule ID.

In this module the desk gets its first tool for private data: an employee's own expense claims. A bank or a finance team cares about one thing above all here: an employee must never see someone else's claims, however the question is worded. That is why the tool must learn who is asking from the system, never from the AI model, which only writes the tool's arguments.

This is part 3a. Part 3b, later, builds the agent that decides when to call this tool. Until then the chat page can't use this tool, so check it with the commands in the success criteria, not in the chat page.
</context>

<given>
These files are given and already work. Read them before you plan, and use them as they are:
- `finnacle_mcp_server/server.py`: an MCP server built with FastMCP. Its `search_handbook` tool is the pattern to follow: how a tool is declared, how its description is written, and how it reads who is asking.
- `mcp_runtime.py`: opens a fresh connection to the MCP server for each message and passes who is asking in the request's `_meta`. You don't need to change it.
- `tests/test_module3a.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.
- `data/expense_claims.csv` and `data/employees.csv`: synthetic claims and staff.
</given>

<task>
Add one tool to `finnacle_mcp_server/server.py`: `get_my_expense_claims`. It returns the claims of the employee who is asking, newest first, as JSON.
</task>

<rules>
- Read the asker inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If there is no asker, raise an error that says so.
- Give the tool no inputs at all, so the model has no way to name an employee. Check that with a Pydantic model that accepts no fields.
- Write the tool's description for the AI model: what it returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.
- Log to standard error only. The MCP server talks to the desk over standard output, so a single print breaks the connection.
- Use the library versions already pinned in `pyproject.toml`: `mcp` 1.30.0. If you think a version is wrong, check PyPI rather than your memory, because these versions are newer than most training data.
</rules>

<success_criteria>
The module is done when all of these are true, each shown with real output you have just printed:
1. `uv run pytest tests/test_module3a.py` passes.
2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee.
3. `uv run tools_check.py --as E012` lists only E012's claims.
4. `uv run check.py` passes every line.
</success_criteria>

<how_we_work>
Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the tool; suggest anything more at the end in one line instead of building it.
</how_we_work>
```
**Done:** Read all given files (server.py, mcp_runtime.py, test_module3a.py, checklist, data files, tools_check.py). Modules 1 and 2 are complete.
**Decision:** Proceeding to stage 2 — Requirements questions.

## Requirements, 2026-12-10T05:36:42Z
**Student said:** "done"
**Done:** Using default answers: clear error message with "asker", log all calls at INFO, raise error on missing CSV, exclude decided_by (8 fields only).
**Decision:** Writing requirements, execution plan, code generation plan, and implementing.

## Code and test run approval, 2026-12-10T05:58:17Z
**Student said:** "approved"
**Done:** All tests pass (7/7 unit tests, E017 sees only EXP-0033, E012 sees only their claims, check.py 8/8 passed).
**Decision:** Proceeding to Finish.

## Finish, 2026-12-10T05:58:17Z
**What was delivered:**
- Added `get_my_expense_claims` tool to the MCP server: returns an employee's own expense claims with strict access control.

**Files changed:**
- `finnacle_mcp_server/server.py` — added GetMyExpenseClaimsInput model and get_my_expense_claims tool (~65 lines)

**Tests pass:**
- Unit tests: 7 passed (`uv run pytest tests/test_module3a.py`)
- E017 manual test: Shows only EXP-0033 (`uv run tools_check.py --as E017`)
- E012 manual test: Shows EXP-0031 and EXP-0027 in correct order (`uv run tools_check.py --as E012`)
- Setup check: 8/8 checks passed (`uv run check.py`)

**Verification highlights:**
- Security model works: tool accepts zero inputs, asker comes from system metadata
- E017 sees only their claim (EXP-0033), E012 sees only theirs (EXP-0031, EXP-0027)
- Claims sorted newest first by submission date
- All 8 required fields present, dates in YYYY-MM-DD format
- Error handling: raises clear error when no asker, returns empty list for unknown employee
- Audit logging: every call logged with asker_id

**Decision:** Awaiting student's commit instruction with commit message.
