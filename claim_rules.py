"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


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
    # Step 1: Parse the expense_date string to a date object
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Step 2: Build a set of (normalized_vendor, date) pairs from earlier_claims
    def normalize_vendor(vendor: str) -> str:
        """Normalize vendor by uppercasing and collapsing whitespace."""
        return " ".join(vendor.split()).upper()
    
    earlier_set = {
        (normalize_vendor(c["vendor"]), c["expense_date"])
        for c in earlier_claims
    }
    
    # Helper to format rupees with commas and whole numbers where appropriate
    def format_rupees(amount: float) -> str:
        if float(amount).is_integer():
            return f"₹{amount:,.0f}"
        return f"₹{amount:,.2f}"
    
    checks = []
    
    # Step 3: Check FIN-001 meal limit
    grade = claim["grade"]
    amount = float(claim["amount"])
    meal_limits = rules["meal_limit"]
    
    if grade and grade in meal_limits:
        limit = meal_limits[grade]
        fin001_passed = amount <= limit
        checks.append({
            "rule_id": "FIN-001",
            "name": "Meal limit for grade",
            "checked": f"{format_rupees(amount)} against the grade {grade} limit of {format_rupees(limit)}",
            "passed": fin001_passed
        })
    else:
        # No limit known for this grade
        checks.append({
            "rule_id": "FIN-001",
            "name": "Meal limit for grade",
            "checked": f"grade {grade or '(empty)'}: no limit on the rule card",
            "passed": False
        })
    
    # Step 4: Check FIN-003 deadline
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    fin003_passed = age_days <= max_age
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "Claim filed within 30 days",
        "checked": f"expense date {claim['expense_date']} is {age_days} days old",
        "passed": fin003_passed
    })
    
    # Step 5: Check FIN-008 duplicate
    normalized_vendor = normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor, claim["expense_date"]) in earlier_set
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": f"{claim['vendor']} on {claim['expense_date']}",
        "passed": not is_duplicate
    })
    
    # Step 6: Decide the outcome based on which checks passed
    fin001_passed = checks[0]["passed"]
    fin003_passed = checks[1]["passed"]
    fin008_passed = checks[2]["passed"]
    
    # If duplicate (FIN-008 failed), refuse under FIN-008
    if not fin008_passed:
        return {
            "decision": "refused",
            "decided_by": "FIN-008",
            "checks": checks
        }
    
    # If past deadline (FIN-003 failed), refuse under FIN-003
    if not fin003_passed:
        return {
            "decision": "refused",
            "decided_by": "FIN-003",
            "checks": checks
        }
    
    # If meal limit failed (FIN-001 failed), manager review
    if not fin001_passed:
        return {
            "decision": "manager_review",
            "decided_by": "",
            "checks": checks
        }
    
    # All three passed: approve
    return {
        "decision": "approved",
        "decided_by": "AUTO-001",
        "checks": checks
    }
