# Code Generation Plan: Module 4

## File: `claim_rules.py`

### Step 1: Import datetime.date if not already imported
- [x] Check imports at top of file
- [x] `datetime.date` is already imported, no change needed

### Step 2: Initialize checks list and decision variables
- [x] Create empty `checks = []` list
- [x] Set `decision = "manager_review"` and `decided_by = ""` as defaults

### Step 3: Parse and validate the expense date
- [x] Try to parse `claim["expense_date"]` with `datetime.strptime(claim["expense_date"], "%Y-%m-%d").date()`
- [x] Catch `ValueError` exception
- [x] If parsing fails, return `{"decision": "manager_review", "decided_by": "", "checks": []}`

### Step 4: Build duplicate detection set
- [x] Create helper function `normalize_vendor(vendor: str) -> str` that:
  - [x] Strips leading/trailing whitespace with `.strip()`
  - [x] Converts to uppercase with `.upper()`
  - [x] Collapses multiple spaces to one with `re.sub(r'\s+', ' ', vendor)`
- [x] Import `re` module at top of file
- [x] Loop through `earlier_claims` and build set of tuples: `{(normalize_vendor(c["vendor"]), datetime.strptime(c["expense_date"], "%Y-%m-%d").date()) for c in earlier_claims}`
- [x] Store in variable `earlier_set`

### Step 5: Check FIN-001 (meal limit by grade)
- [x] Get `grade = claim["grade"]`
- [x] Get `amount = claim["amount"]`
- [x] Check if `grade in rules["meal_limit"]`
- [x] If grade not found:
  - [x] Append check: `{"rule_id": "FIN-001", "name": "Meal limit by grade", "checked": f"Grade '{grade}' not found in rules", "passed": False}`
  - [x] Keep `decision = "manager_review"` and `decided_by = ""`
- [x] Else get `limit = rules["meal_limit"][grade]`
- [x] If `amount <= limit`:
  - [x] Append check: `{"rule_id": "FIN-001", "name": "Meal limit by grade", "checked": f"Grade {grade} expense of {amount:.2f} yen is within the limit of {limit:.2f} yen", "passed": True}`
  - [x] Update `decision = "approved"` (may change later)
- [x] Else `amount > limit`:
  - [x] Append check: `{"rule_id": "FIN-001", "name": "Meal limit by grade", "checked": f"Grade {grade} expense of {amount:.2f} yen exceeds the limit of {limit:.2f} yen", "passed": False}`
  - [x] Keep `decision = "manager_review"` and `decided_by = ""`

### Step 6: Check FIN-003 (30-day deadline)
- [x] Calculate `days_ago = (today - expense_date).days`
- [x] Get `max_age = rules["max_age_days"]`
- [x] If `days_ago <= max_age`:
  - [x] Append check: `{"rule_id": "FIN-003", "name": "30-day deadline", "checked": f"Receipt from {expense_date}, {days_ago} days ago, is within {max_age}-day deadline", "passed": True}`
  - [x] If FIN-001 passed, keep `decision = "approved"` (may change by FIN-008)
- [x] Else `days_ago > max_age`:
  - [x] Append check: `{"rule_id": "FIN-003", "name": "30-day deadline", "checked": f"Receipt from {expense_date}, {days_ago} days ago, exceeds {max_age}-day deadline", "passed": False}`
  - [x] Update `decision = "refused"` and `decided_by = "FIN-003"` (may be overridden by FIN-008)

### Step 7: Check FIN-008 (duplicate)
- [x] Normalize current claim's vendor: `norm_vendor = normalize_vendor(claim["vendor"])`
- [x] Create tuple: `current_pair = (norm_vendor, expense_date)`
- [x] If `current_pair in earlier_set`:
  - [x] Append check: `{"rule_id": "FIN-008", "name": "No duplicates", "checked": f"Duplicate claim for vendor {claim['vendor']} on {expense_date}", "passed": False}`
  - [x] Update `decision = "refused"` and `decided_by = "FIN-008"` (highest priority refusal)
- [x] Else:
  - [x] Append check: `{"rule_id": "FIN-008", "name": "No duplicates", "checked": f"No duplicate found for vendor {claim['vendor']} on {expense_date}", "passed": False}`
  - [x] Keep current decision (approved if all passed, refused by FIN-003 if deadline failed, manager_review if FIN-001 failed)

### Step 8: Finalize decision for approval
- [x] If all three checks passed (`all(c["passed"] for c in checks)`):
  - [x] Set `decision = "approved"` and `decided_by = "AUTO-001"`
- [x] Else decision already set by priority: FIN-008 > FIN-003 > manager_review

### Step 9: Return result dictionary
- [x] Return `{"decision": decision, "decided_by": decided_by, "checks": checks}`

### Step 10: Remove the NotImplementedError line
- [x] Delete `raise NotImplementedError("Module 4: fill in decide_claim()")`
