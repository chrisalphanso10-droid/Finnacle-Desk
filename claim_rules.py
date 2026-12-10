"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

import re
from datetime import date, datetime


def normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: strip, uppercase, collapse multiple spaces."""
    return re.sub(r'\s+', ' ', vendor.strip().upper())


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Initialize
    checks = []
    decision = "manager_review"
    decided_by = ""
    
    # Parse and validate expense date
    try:
        expense_date = datetime.strptime(claim["expense_date"], "%Y-%m-%d").date()
    except ValueError:
        return {"decision": "manager_review", "decided_by": "", "checks": []}
    
    # Build duplicate detection set
    earlier_set = set()
    for c in earlier_claims:
        try:
            earlier_date = datetime.strptime(c["expense_date"], "%Y-%m-%d").date()
            earlier_set.add((normalize_vendor(c["vendor"]), earlier_date))
        except (ValueError, KeyError):
            pass  # Skip malformed earlier claims
    
    # Check FIN-001 (meal limit by grade)
    grade = claim["grade"]
    amount = claim["amount"]
    
    if grade not in rules["meal_limit"]:
        checks.append({
            "rule_id": "FIN-001",
            "name": "Meal limit by grade",
            "checked": f"Grade '{grade}' not found in rules",
            "passed": False
        })
        decision = "manager_review"
        decided_by = ""
    else:
        limit = rules["meal_limit"][grade]
        if amount <= limit:
            checks.append({
                "rule_id": "FIN-001",
                "name": "Meal limit by grade",
                "checked": f"Grade {grade} expense of {amount:.2f} yen is within the limit of {limit:.2f} yen",
                "passed": True
            })
            decision = "approved"
        else:
            checks.append({
                "rule_id": "FIN-001",
                "name": "Meal limit by grade",
                "checked": f"Grade {grade} expense of {amount:.2f} yen exceeds the limit of {limit:.2f} yen",
                "passed": False
            })
            decision = "manager_review"
            decided_by = ""
    
    # Check FIN-003 (30-day deadline)
    days_ago = (today - expense_date).days
    max_age = rules["max_age_days"]
    
    if days_ago <= max_age:
        checks.append({
            "rule_id": "FIN-003",
            "name": "30-day deadline",
            "checked": f"Receipt from {expense_date}, {days_ago} days ago, is within {max_age}-day deadline",
            "passed": True
        })
    else:
        checks.append({
            "rule_id": "FIN-003",
            "name": "30-day deadline",
            "checked": f"Receipt from {expense_date}, {days_ago} days ago, exceeds {max_age}-day deadline",
            "passed": False
        })
        decision = "refused"
        decided_by = "FIN-003"
    
    # Check FIN-008 (duplicate)
    norm_vendor = normalize_vendor(claim["vendor"])
    current_pair = (norm_vendor, expense_date)
    
    if current_pair in earlier_set:
        checks.append({
            "rule_id": "FIN-008",
            "name": "No duplicates",
            "checked": f"Duplicate claim for vendor {claim['vendor']} on {expense_date}",
            "passed": False
        })
        decision = "refused"
        decided_by = "FIN-008"
    else:
        checks.append({
            "rule_id": "FIN-008",
            "name": "No duplicates",
            "checked": f"No duplicate found for vendor {claim['vendor']} on {expense_date}",
            "passed": True
        })
    
    # Finalize decision for approval
    if all(c["passed"] for c in checks):
        decision = "approved"
        decided_by = "AUTO-001"
    
    return {"decision": decision, "decided_by": decided_by, "checks": checks}

