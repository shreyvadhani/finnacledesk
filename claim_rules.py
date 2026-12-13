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
    from datetime import datetime
    
    # Step 1: Parse the expense_date string to a date object
    expense_date = datetime.strptime(claim["expense_date"], "%Y-%m-%d").date()
    
    # Step 2: Build a set of (normalized_vendor, date) pairs from earlier_claims for duplicate detection
    def normalize_vendor(vendor: str) -> str:
        """Normalize vendor name: lowercase, collapse multiple spaces to one."""
        return " ".join(vendor.split()).lower()
    
    earlier_set = {
        (normalize_vendor(c["vendor"]), c["expense_date"])
        for c in earlier_claims
    }
    
    # Step 3: Check FIN-001 (meal limit)
    grade = claim["grade"]
    amount = claim["amount"]
    meal_limits = rules["meal_limit"]
    
    if grade and grade in meal_limits:
        limit = meal_limits[grade]
        fin001_passed = amount <= limit
        fin001_checked = f"Amount ₹{amount:,.0f} against grade {grade} limit ₹{limit:,.0f}"
    else:
        fin001_passed = False
        fin001_checked = f"Grade '{grade}': no limit known" if grade else "No grade provided"
    
    fin001 = {
        "rule_id": "FIN-001",
        "name": "Meal expense within grade limit",
        "checked": fin001_checked,
        "passed": fin001_passed
    }
    
    # Step 4: Check FIN-003 (deadline)
    max_age_days = rules["max_age_days"]
    age_days = (today - expense_date).days
    
    if age_days < 0:
        # Future date
        fin003_passed = False
        fin003_checked = f"Expense date {claim['expense_date']} is {-age_days} days in the future"
    elif age_days <= max_age_days:
        fin003_passed = True
        fin003_checked = f"Expense date {claim['expense_date']} is {age_days} days old (within {max_age_days}-day limit)"
    else:
        fin003_passed = False
        fin003_checked = f"Expense date {claim['expense_date']} is {age_days} days old (exceeds {max_age_days}-day limit)"
    
    fin003 = {
        "rule_id": "FIN-003",
        "name": "Expense within 30-day deadline",
        "checked": fin003_checked,
        "passed": fin003_passed
    }
    
    # Step 5: Check FIN-008 (duplicate)
    normalized_vendor = normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor, claim["expense_date"]) in earlier_set
    
    fin008 = {
        "rule_id": "FIN-008",
        "name": "No duplicate claim",
        "checked": f"Vendor '{claim['vendor']}' on {claim['expense_date']}: {'duplicate found' if is_duplicate else 'no duplicate'}",
        "passed": not is_duplicate
    }
    
    # Step 6: Decide the outcome based on which checks passed
    checks = [fin001, fin003, fin008]
    
    # Priority: FIN-008 (duplicate) > FIN-003 (deadline) > FIN-001 (meal limit)
    if not fin008["passed"]:
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003["passed"]:
        decision = "refused"
        decided_by = "FIN-003"
    elif not fin001["passed"]:
        decision = "manager_review"
        decided_by = ""
    else:
        # All three checks passed
        decision = "approved"
        decided_by = "AUTO-001"
    
    # Step 7: Return the result
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
