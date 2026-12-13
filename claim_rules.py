"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: strip, lowercase, collapse multiple spaces to one."""
    return " ".join(vendor.strip().lower().split())


def _rupees(amount: float) -> str:
    """Format amount as rupees with comma thousands separator."""
    return f"₹{amount:,.0f}" if float(amount).is_integer() else f"₹{amount:,.2f}"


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
    # Parse expense_date to datetime.date
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Build duplicate detection set
    duplicates = {
        (_normalize_vendor(ec["vendor"]), ec["expense_date"])
        for ec in earlier_claims
    }
    
    # FIN-001: Meal limit check
    grade = claim["grade"]
    amount = float(claim["amount"])
    meal_limits = rules["meal_limit"]
    
    if grade in meal_limits:
        limit = meal_limits[grade]
        fin001_passed = amount <= limit
        fin001_checked = f"{_rupees(amount)} against the grade {grade} limit of {_rupees(limit)}"
    else:
        fin001_passed = False
        fin001_checked = f"grade {grade or '(empty)'} has no known meal limit"
    
    fin001_check = {
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": fin001_checked,
        "passed": fin001_passed
    }
    
    # FIN-003: Deadline check
    max_age_days = rules["max_age_days"]
    age_days = (today - expense_date).days
    fin003_passed = age_days <= max_age_days
    fin003_checked = f"{age_days} days old, limit is {max_age_days} days"
    
    fin003_check = {
        "rule_id": "FIN-003",
        "name": "Submission deadline",
        "checked": fin003_checked,
        "passed": fin003_passed
    }
    
    # FIN-008: Duplicate check
    normalized_vendor = _normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor, claim["expense_date"]) in duplicates
    fin008_passed = not is_duplicate
    
    if is_duplicate:
        fin008_checked = f"duplicate found: {claim['vendor']} on {claim['expense_date']}"
    else:
        fin008_checked = f"no duplicate of {claim['vendor']} on {claim['expense_date']}"
    
    fin008_check = {
        "rule_id": "FIN-008",
        "name": "Duplicate claim",
        "checked": fin008_checked,
        "passed": fin008_passed
    }
    
    # Build checks list in order
    checks = [fin001_check, fin003_check, fin008_check]
    
    # Apply decision logic
    if not fin008_passed:  # Duplicate
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:  # Past deadline
        decision = "refused"
        decided_by = "FIN-003"
    elif not fin001_passed:  # Over limit or unknown grade
        decision = "manager_review"
        decided_by = ""
    else:  # All checks passed
        decision = "approved"
        decided_by = "AUTO-001"
    
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
