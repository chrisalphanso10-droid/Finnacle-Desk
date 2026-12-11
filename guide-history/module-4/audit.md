# Audit Trail: Module 4

## Finish, 2026-12-10T16:57:32Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 4: deciding a claim in code"."
**Done:** Updated guide-state.md to Finish stage. All tests passed: Module 4 (11/11), full suite (43/43), check.py (8/8), manual RC-14 test approved with AUTO-001.
**Decision:** Preparing to stage files, check for keys, and commit.

## Code and test run, 2026-12-10T16:43:38Z
**Student said:** "approved"
**Done:** Code generation plan approved.
**Decision:** Moving to code implementation and testing.

## Code generation plan, 2026-12-10T16:42:05Z
**Student said:** "approved"
**Done:** Execution plan approved.
**Decision:** Moving to code generation plan stage.

## Execution plan, 2026-12-10T16:39:49Z
**Student said:** "proceed"
**Done:** Requirements approved.
**Decision:** Moving to execution plan stage.

## Requirements, 2026-12-10T16:38:09Z
**Student said:** "done"
**Done:** Reviewed requirement verification questions, confirmed answers (A, A, A, B, B, A).
**Decision:** Proceeding to write requirements.md.

## Start, 2026-12-10T16:25:33Z
**Student said:**
```
# Module 4: deciding a claim in code

You are building FinnacleDesk, a helpdesk that uses an AI agent and other AI pieces to help financial staff. The agent can answer staff questions about expense rules from the handbook, and it can file an employee's claim for them. That work is done; your job in this module is to build the piece that actually decides whether the claim is approved or refused, in code.

You will fill in `decide_claim()` in `claim_rules.py`, a function that takes a claim and the company's rules and returns a decision. The earlier modules have read the receipt with Gemini (which can still hallucinate), and have searched the handbook with RAG (which can still cite the wrong rule). Now that we've reached an actual yes-or-no decision, we don't trust another AI call. This function enforces the company's rules in code that the user writes and that we can test, audit, and trust.

## What to build

Finish the `decide_claim()` function in `claim_rules.py` so that it checks three rules:

**FIN-001** (meal limit by grade): approved if the amount is ≤ the limit for the employee's grade; refused if over. The limits come from the `rules` argument. If the employee's grade is not in that dictionary, send the claim to manager review (explained below), not to approval.

**FIN-003** (30-day deadline): refused if the receipt is from more than 30 days before `today`. The number of days comes from `rules["max_age_days"]`.

**FIN-008** (no duplicates): refused if any claim in `earlier_claims` matches this claim's vendor and expense date. Find duplicates with a set of `(vendor, date)` pairs, so the lookup is O(1). To build that set you will loop the `earlier_claims` list, but you do that once, not once per claim. When comparing vendors, ignore differences in capitals and extra spaces: "Kitchen  Deli" and "kitchen deli" are the same vendor.

Your function also compares dates as dates, never as text. It receives the claim's `expense_date` as a string in `YYYY-MM-DD` format and the `today` argument as a `datetime.date` object; before any date arithmetic, turn the expense date into a `date` too.

If a claim fails a rule, your function refuses it immediately and records which rule refused it. If the claim passes all three, it's approved. The order is: FIN-001, then FIN-003, then FIN-008. Record every rule you check, in that order, whether it passed or not. (One test expects to see FIN-008 checked for a duplicate claim even though the deadline had already failed. That happens if you check in order and record everything.)

Anything you can't clearly approve goes to manager review, not to approval. Manager review is a third outcome, different from approval and from refusal. It means: a human decides. Use it for the case where the grade is not in the rules dictionary, since you can't approve (you don't have a limit) and you can't refuse (you don't have proof that the amount is too high).

## Already written for you

`src/finnacledesk/agent/claim_decision.py` has a `decide()` function that gathers the claim, the rules, and the list of earlier claims and passes them to your `decide_claim()`. You will not change `decide()`: the student is going to build it by hand in class.

`tests/test_module4.py` holds the tests. They are locked: match their expectations exactly.

## The shape of the code

```python
def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
```

**Inputs:**

- `claim`: a dictionary with `employee_id` (str), `grade` (str), `vendor` (str), `expense_date` (YYYY-MM-DD string), and `amount` (a number).
- `rules`: a dictionary with `meal_limit` (a dictionary from grade to limit, as a float) and `max_age_days` (an int, usually 30).
- `earlier_claims`: a list of dictionaries, each with `vendor` (str) and `expense_date` (YYYY-MM-DD string). These are the claims we've approved in the past for this employee.
- `today`: a `datetime.date` object, the reference date for the age check.

**Output:** a dictionary with three keys:

- `decision`: one of `"approved"`, `"refused"`, or `"manager_review"`.
- `decided_by`: the ID of the rule that made the decision (e.g. `"FIN-001"`, `"FIN-003"`, `"FIN-008"`, `"AUTO-001"` if approved), or the empty string `""` if manager review.
- `checks`: a list of dictionaries, one per rule you checked, in order. Each check has:
  - `rule_id` (str): e.g. `"FIN-001"`.
  - `name` (str): a short name, e.g. `"Meal limit by grade"`.
  - `checked` (str): a one-line description of what you checked, e.g. `"Grade 2 expense of 850.00 yen is within the limit of 2000.00 yen"` or `"Receipt from 2026-10-05, 25 days ago, is within 30-day deadline"`.
  - `passed` (bool): `True` if this claim passed this rule, `False` if it failed.

## What done looks like

You will know you are done when:

1. All tests in `tests/test_module4.py` pass, run with `pytest tests/test_module4.py -v`.
2. The full test suite still passes (`pytest -v`).
3. `uv run check.py` still shows 8 / 8.
4. You can run `uv run ask.py --receipt receipts/RC-14.png --as E012`, then call the agent to file the claim with `file it`, and the terminal prints `Approved automatically (AUTO-001)` with the three checks listed.

Commit with the message: `Module 4: deciding a claim in code`

## A note on design

We're building this function in pure Python, with no AI call, no access to files, no database query, and no clock. The caller passes in everything the function needs. That design is what makes the function easy to test and easy to trust: it has no side effects and no hidden state. If you give it the same inputs twice, you get the same output twice. This is not the only way to build software, but it is a way that works well for decisions that have to be right, that have to be auditable, and that a court or a regulator might ask about.
```
**Done:** Read the module prompt, existing files (`claim_rules.py`, `claim_decision.py`, `tests/test_module4.py`, `checklists/module-4.md`), and project context from earlier modules.
**Decision:** Starting Module 4 Requirements stage.
