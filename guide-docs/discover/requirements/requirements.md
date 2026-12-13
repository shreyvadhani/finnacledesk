# Requirements: Module 4 — decide_claim()

## Goal

Implement `decide_claim()` in `claim_rules.py` to apply three finance rules (FIN-001, FIN-003, FIN-008) in plain Python and return a decision: approved, refused, or manager_review. This function is pure—no AI, files, database, or clock—so it can be tested reliably and can't be fooled by text on a receipt.

## Functional Requirements

### FR-1: Check meal limit by grade (FIN-001)
The function checks the claim amount against the meal limit for the employee's grade. The limits come from the `rules` dict: grade "1" = ₹1,500, grade "2" = ₹2,000, grade "3" = ₹2,500. A claim at or under the limit passes. A claim over the limit fails. If the grade is empty or not in the meal_limit dict, the check fails (not clearly fine).

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`.

### FR-2: Check the 30-day deadline (FIN-003)
The function parses the expense_date string to a date object and calculates how many days old it is: `(today - expense_date).days`. An expense 0 to 30 days old passes. An expense 31 or more days old is refused with decided_by "FIN-003". A future-dated expense (negative age) is sent to manager_review.

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`.

### FR-3: Check for duplicates (FIN-008)
The function builds a set of (normalized_vendor, expense_date) pairs from earlier_claims. Vendor normalization: lowercase, collapse multiple spaces to one, strip leading/trailing spaces. If the current claim's (vendor, date) pair is in the set, it's refused with decided_by "FIN-008". Duplicates take priority over deadline failures.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`, `test_a_duplicate_wins_over_the_deadline`.

### FR-4: Return the decision and checks
The function returns a dict with `decision`, `decided_by`, and `checks` (a list of three check dicts, one per rule, in order: FIN-001, FIN-003, FIN-008). Each check has `rule_id`, `name`, `checked` (a description of what was compared), and `passed` (True/False).

- If all three checks pass: `{"decision": "approved", "decided_by": "AUTO-001"}`.
- If FIN-008 fails: `{"decision": "refused", "decided_by": "FIN-008"}`.
- If FIN-003 fails (and FIN-008 passed): `{"decision": "refused", "decided_by": "FIN-003"}`.
- If FIN-001 fails, or the grade has no limit, or the expense is future-dated: `{"decision": "manager_review", "decided_by": ""}`.

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_each_check_says_what_was_compared`.

## Guardrails

**G-1: Never auto-approve what isn't clearly fine.** The function only returns "approved" if all three checks pass and the grade has a known limit. Anything uncertain (no limit for the grade, future-dated expense, over the limit) goes to "manager_review", never "approved". This prevents auto-approval of suspicious claims.

**How enforced:** The code checks `grade in rules["meal_limit"]` before approving. If the grade is missing or unknown, the meal limit check fails and the decision is "manager_review". If the expense date is in the future, FIN-003 fails and the decision is "manager_review".

**G-2: Keep the function pure and testable.** The function takes all its inputs as arguments (no reading from files, database, or clock) and has no side effects. This makes it easy to test with any combination of inputs and means it can't be influenced by external data or AI output.

**How enforced:** The function signature is `decide_claim(claim, rules, earlier_claims, today)`. Everything it needs is passed in. No calls to `open()`, `datetime.now()`, database libraries, or AI APIs.

**G-3: Refuse duplicates immediately.** A duplicate claim (same vendor and date as an earlier claim) is refused, even if it also fails the deadline. This prevents an employee from filing the same claim twice.

**How enforced:** The code checks FIN-008 (duplicate) after checking FIN-001 and FIN-003, but the decision logic prioritizes FIN-008 over FIN-003 when both fail: "refused" with decided_by "FIN-008".

## How Requirements Will Be Tested

1. **Unit tests:** `uv run pytest tests/test_module4.py` passes all 11 tests, covering each rule, edge cases (exactly at the limit, exactly 30 days, duplicates), and the decision logic.

2. **Integration test:** `uv run ask.py --receipt receipts/RC-14.png --as E012` reads a receipt, then `uv run ask.py "Yes, file it" --as E012` files it and returns "Approved automatically (AUTO-001)", showing that the function integrates with the rest of the desk.

3. **Full test suite:** `uv run pytest` passes all tests from earlier modules, confirming the new code doesn't break existing functionality.

4. **Code quality:** `uv run check.py` passes, showing the code follows the project's style and has no linting errors.
