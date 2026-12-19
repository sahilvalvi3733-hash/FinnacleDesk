"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: collapse multiple spaces to one, convert to uppercase."""
    return " ".join(vendor.split()).upper()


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
    # Step 2: Build the duplicate detection set
    earlier_set = set()
    for c in earlier_claims:
        norm_vendor = _normalize_vendor(c["vendor"])
        expense_dt = date.fromisoformat(c["expense_date"])
        earlier_set.add((norm_vendor, expense_dt))
    
    # Step 3: Parse the current claim's expense date
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Step 4: FIN-001 meal limit check
    grade = claim["grade"]
    limit = rules["meal_limit"].get(grade)
    amount = claim["amount"]
    
    fin001_passed = limit is not None and amount <= limit
    
    if limit is not None:
        # Format with commas for thousands
        amount_str = f"₹{amount:,.0f}" if float(amount).is_integer() else f"₹{amount:,.2f}"
        limit_str = f"₹{limit:,.0f}" if float(limit).is_integer() else f"₹{limit:,.2f}"
        checked_001 = f"{amount_str} against the grade {grade} limit of {limit_str}"
    else:
        amount_str = f"₹{amount:,.0f}" if float(amount).is_integer() else f"₹{amount:,.2f}"
        checked_001 = f"{amount_str} but no limit known for grade '{grade}'"
    
    check_fin001 = {
        "rule_id": "FIN-001",
        "name": "Meal limit",
        "checked": checked_001,
        "passed": fin001_passed
    }
    
    # Step 5: FIN-003 deadline check
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    fin003_passed = age_days <= max_age
    
    checked_003 = f"expense is {age_days} days old (limit: {max_age} days)"
    
    check_fin003 = {
        "rule_id": "FIN-003",
        "name": "Deadline",
        "checked": checked_003,
        "passed": fin003_passed
    }
    
    # Step 6: FIN-008 duplicate check
    norm_vendor = _normalize_vendor(claim["vendor"])
    fin008_passed = (norm_vendor, expense_date) not in earlier_set
    
    checked_008 = f"{norm_vendor} on {expense_date} (checking for duplicate)"
    
    check_fin008 = {
        "rule_id": "FIN-008",
        "name": "Duplicate",
        "checked": checked_008,
        "passed": fin008_passed
    }
    
    # Step 7: Store all three checks in a list
    checks = [check_fin001, check_fin003, check_fin008]
    
    # Step 8: Determine the decision and decided_by
    if not fin008_passed:
        # Duplicate takes precedence
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        # Deadline failure
        decision = "refused"
        decided_by = "FIN-003"
    elif not fin001_passed:
        # Meal limit or unknown grade goes to manager
        decision = "manager_review"
        decided_by = ""
    else:
        # All three passed
        decision = "approved"
        decided_by = "AUTO-001"
    
    # Step 9: Return the result dictionary
    return {"decision": decision, "decided_by": decided_by, "checks": checks}
