# Requirements: Module 4 — deciding a claim in code

## Goal
Implement `decide_claim()` in `claim_rules.py` to enforce three expense claim rules (FIN-001 meal limit by grade, FIN-003 30-day deadline, FIN-008 no duplicates) in pure Python. The function takes a claim and returns a decision (approved, refused, or manager review) with an audit trail of which rules were checked. This module enforces company policy in testable, auditable code that cannot be prompt-jailbroken.

## Functional requirements

**FR-1: Check meal limit by grade (FIN-001)**  
If the claim's amount is at or under the limit for the employee's grade (from `rules["meal_limit"]`), pass. If over, fail and send to manager review. If the grade is not in the dictionary, send to manager review (we can't approve without a known limit).

**FR-2: Check 30-day deadline (FIN-003)**  
Parse the claim's `expense_date` (YYYY-MM-DD string) to a `date` object. If the receipt is from more than `rules["max_age_days"]` days before `today`, fail and refuse. 30 days old passes; 31 days old is refused.

**FR-3: Check for duplicates (FIN-008)**  
Build a set of `(normalized_vendor, expense_date)` pairs from `earlier_claims` once at the start. Normalize vendors by converting to uppercase, stripping leading/trailing spaces, and collapsing multiple internal spaces to one. If the current claim's normalized vendor and date match any pair in the set, fail and refuse.

**FR-4: Check all three rules, record all checks**  
Check FIN-001, then FIN-003, then FIN-008, in that order. Record every check in a list with `rule_id`, `name`, `checked` (what was compared), and `passed` (bool). Do not stop after the first failure; check all three and record all three.

**FR-5: Decide based on failure priority**  
If all three pass, approve with `decided_by` = `"AUTO-001"`. If any fail, pick the decision by priority: duplicates (FIN-008) win over deadline (FIN-003), which wins over meal limit issues. Over-limit or unknown grade from FIN-001 goes to manager review with `decided_by` = `""` (empty string). Late claims are refused by FIN-003. Duplicates are refused by FIN-008.

**FR-6: Handle invalid input defensively**  
If the expense date is not in `YYYY-MM-DD` format or is invalid, return manager review with `decided_by` = `""` and an empty checks list. The function does not crash; it escalates to a human.

**FR-7: Pure function with no side effects**  
`decide_claim()` does not call AI, read files, query databases, or check the system clock. All inputs come from arguments; all outputs go into the return value. The function is deterministic and testable.

## Guardrails

**G-1: Never approve without a known limit**  
If the employee's grade is not in `rules["meal_limit"]`, the function must not approve the claim. It goes to manager review. This prevents approval of amounts we cannot verify.

**G-2: Never approve a claim over the limit**  
If `amount > rules["meal_limit"][grade]`, the function must not set `decision` = `"approved"`. It goes to manager review. The code enforces that only amounts at or under the limit can be auto-approved.

**G-3: Refuse duplicates and late claims, never approve**  
If FIN-003 or FIN-008 fail, `decision` must be `"refused"`, never `"approved"`. These are hard refusals, not manager reviews.

**G-4: Date comparison is by date objects, not strings**  
The function must parse `expense_date` to `datetime.date` before any arithmetic. String comparison of dates (e.g. "2026-12-01" < "2026-11-30") produces wrong results and is forbidden.

**G-5: Vendor comparison ignores case and spaces**  
When checking for duplicates, vendors are normalized: uppercase, stripped, and multiple spaces collapsed. "Cafe Aroma", "CAFE AROMA", and "cafe  aroma" must all match.

## How requirements will be tested

- **FR-1, G-1, G-2**: `test_exactly_at_the_meal_limit_passes` (2500 for grade 3 passes), `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` (2501 → manager review), `test_the_limit_depends_on_the_grade` (1800 for grade 1 → review, for grade 2 → approved), `test_no_known_limit_for_the_grade_goes_to_the_manager` (empty grade → manager review).
- **FR-2, G-3, G-4**: `test_thirty_days_old_passes` (2026-11-09 from 2026-12-09 is 30 days → approved), `test_thirty_one_days_old_is_refused_by_fin_003` (2026-11-08 is 31 days → refused, FIN-003).
- **FR-3, G-3, G-5**: `test_a_duplicate_is_refused_by_fin_008` ("Cafe  Aroma " matches earlier "CAFE AROMA" → refused, FIN-008), `test_same_vendor_on_another_day_is_not_a_duplicate` (vendor match but different date → approved).
- **FR-4**: `test_a_claim_that_passes_all_three_rules_is_approved` (checks list has FIN-001, FIN-003, FIN-008 in order, all passed).
- **FR-5**: `test_a_duplicate_wins_over_the_deadline` (claim is 38 days old and a duplicate → refused by FIN-008, not FIN-003).
- **FR-7**: All tests pass with no AI, files, or database; function is called with explicit `today` argument instead of reading system clock.

Manual test: `uv run ask.py --receipt receipts/RC-14.png --as E012`, then file the claim → prints "Approved automatically (AUTO-001)" with three checks listed.
