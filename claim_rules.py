"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: uppercase and collapse whitespace."""
    return " ".join(vendor.upper().split())


def format_amount(amt: float) -> str:
    """Format amount as rupees with comma separator."""
    if float(amt).is_integer():
        return f"₹{int(amt):,}"
    return f"₹{amt:,.2f}"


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
    # Step 1: Parse inputs and set up data structures
    expense_date = date.fromisoformat(claim["expense_date"])
    meal_limit = rules["meal_limit"]
    max_age_days = rules["max_age_days"]
    employee_grade = claim["grade"]
    amount = claim["amount"]
    vendor = claim["vendor"]
    
    # Step 2: Build duplicate detection set
    earlier_set = set()
    for earlier in earlier_claims:
        earlier_vendor_norm = normalize_vendor(earlier["vendor"])
        earlier_date = date.fromisoformat(earlier["expense_date"])
        earlier_set.add((earlier_vendor_norm, earlier_date))
    
    # Step 3: Evaluate FIN-001 (meal limit check)
    limit = meal_limit.get(employee_grade)
    if limit is not None:
        limit_passed = amount <= limit
        limit_checked = f"{format_amount(amount)} against the grade {employee_grade} limit of {format_amount(limit)}"
    else:
        limit_passed = False
        limit_checked = f"grade '{employee_grade}' has no configured meal limit"
    
    limit_check = {
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": limit_checked,
        "passed": limit_passed
    }
    
    # Step 4: Evaluate FIN-003 (deadline check)
    age_days = (today - expense_date).days
    deadline_passed = age_days <= max_age_days
    deadline_checked = f"{age_days} days old against a maximum of {max_age_days} days"
    
    deadline_check = {
        "rule_id": "FIN-003",
        "name": "Submission deadline",
        "checked": deadline_checked,
        "passed": deadline_passed
    }
    
    # Step 5: Evaluate FIN-008 (duplicate check)
    vendor_norm = normalize_vendor(vendor)
    current_pair = (vendor_norm, expense_date)
    is_duplicate = current_pair in earlier_set
    
    if is_duplicate:
        dup_checked = f"{vendor_norm} on {expense_date} matches an earlier claim"
    else:
        dup_checked = f"{vendor_norm} on {expense_date} compared against {len(earlier_claims)} earlier claims"
    
    dup_check = {
        "rule_id": "FIN-008",
        "name": "Duplicate claim",
        "checked": dup_checked,
        "passed": not is_duplicate
    }
    
    # Step 6: Collect checks in order
    checks = [limit_check, deadline_check, dup_check]
    
    # Step 7: Apply decision priority and return result
    if not dup_check["passed"]:
        # Duplicate wins over everything
        return {
            "decision": "refused",
            "decided_by": "FIN-008",
            "checks": checks
        }
    elif not deadline_check["passed"]:
        # Late claim (and not a duplicate)
        return {
            "decision": "refused",
            "decided_by": "FIN-003",
            "checks": checks
        }
    elif limit_check["passed"] and deadline_check["passed"] and dup_check["passed"]:
        # All three rules pass
        return {
            "decision": "approved",
            "decided_by": "AUTO-001",
            "checks": checks
        }
    else:
        # Something unclear (over limit, unknown grade, etc.)
        return {
            "decision": "manager_review",
            "decided_by": "",
            "checks": checks
        }
