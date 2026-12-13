# Code Generation Plan: Module 4

## Steps to implement decide_claim() in claim_rules.py

- [x] **Step 1:** Parse the expense_date string to a datetime.date object using `datetime.datetime.strptime(claim["expense_date"], "%Y-%m-%d").date()`.

- [x] **Step 2:** Build a set of (normalized_vendor, expense_date) pairs from earlier_claims. Normalize each vendor by converting to lowercase, collapsing multiple spaces to single spaces with `" ".join(vendor.split())`, which also strips leading/trailing spaces.

- [x] **Step 3:** Check FIN-001 (meal limit). Get the grade from the claim. Look up the limit in `rules["meal_limit"].get(grade)`. If the grade has no limit (not in the dict, or grade is empty), the check fails. If the amount is at or under the limit, it passes. Record the check with rule_id "FIN-001", name "Meal expense within grade limit", checked showing the amount and limit (or "no limit for grade"), and passed True/False.

- [x] **Step 4:** Check FIN-003 (deadline). Calculate the age: `(today - expense_date).days`. If the age is negative (future date), the check fails. If the age is 0 to 30, it passes. If 31 or more, it fails. Record the check with rule_id "FIN-003", name "Expense within 30-day deadline", checked showing the date and age, and passed True/False.

- [x] **Step 5:** Check FIN-008 (duplicate). Normalize the claim's vendor and check if `(normalized_vendor, expense_date)` is in the set built in Step 2. If it's in the set, the check fails (duplicate). Otherwise it passes. Record the check with rule_id "FIN-008", name "No duplicate claim", checked showing the vendor and date (and whether it's a duplicate), and passed True/False.

- [x] **Step 6:** Decide the outcome based on which checks passed. Priority order: FIN-008 (duplicate) first, then FIN-003 (deadline), then FIN-001 (meal limit). If the duplicate check failed, return decision "refused" with decided_by "FIN-008". If the deadline check failed (and duplicate passed), return decision "refused" with decided_by "FIN-003". If the meal limit check failed, or the grade has no limit, or the date is in the future, return decision "manager_review" with decided_by "". If all three checks passed, return decision "approved" with decided_by "AUTO-001".

- [x] **Step 7:** Return the dict with keys `decision`, `decided_by`, and `checks` (the list of three check dicts from Steps 3-5).

- [x] **Step 8:** Remove the `raise NotImplementedError(...)` line.
