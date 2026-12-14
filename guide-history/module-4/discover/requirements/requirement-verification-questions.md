# Requirement Verification Questions: Module 4

## Questions

### 1. What should happen if the expense_date in the claim is in the future (after today)?

**Options:**
- A. Refuse it with FIN-003 (treating it as if it's too old)
- B. Send to manager_review (not clearly fine)
- C. Allow it to pass FIN-003 (it's within 30 days)
- **D. Send to manager_review (future dates are suspicious) [RECOMMENDED]** — A future-dated expense is unusual and should be reviewed by a person, not auto-approved.

[Answer]: A

### 2. When normalizing vendor names for duplicate detection, should we also remove punctuation (like "Café" vs "Cafe")?

**Options:**
- A. Yes, strip all punctuation to match more aggressively
- **B. No, only normalize spaces and capitals [RECOMMENDED]** — The task says "ignoring capitals and extra spaces" but doesn't mention punctuation. Keep it simple and follow what's specified.
- C. Remove only common punctuation like dots and commas
- D. Other (please describe)

[Answer]: B

### 3. If the claim has an expense_date that is exactly 30 days before today, does it pass or fail FIN-003?

**Options:**
- **A. Pass (at most 30 days old means 30 passes, 31 fails) [RECOMMENDED]** — The docstring says "at most max_age_days old passes (30 days passes, 31 fails)" and the test confirms this.
- B. Fail (30 days is too old)
- C. Send to manager_review
- D. Other (please describe)

[Answer]: A

### 4. For the "checked" field in each check result, how detailed should the comparison description be?

**Options:**
- A. Just the rule number
- B. The values being compared (e.g., "2600 against limit 2500")
- **C. A short phrase with the values (e.g., "Amount ₹2,600 against grade 3 limit ₹2,500") [RECOMMENDED]** — The test `test_each_check_says_what_was_compared` requires that check["checked"] is truthy and descriptive.
- D. Other (please describe)

[Answer]: C

### 5. When an expense_date arrives as a string "YYYY-MM-DD", should decide_claim() parse it or expect a date object?

**Options:**
- A. Parse the string inside decide_claim()
- **B. The docstring says claim contains "expense_date (YYYY-MM-DD)", so parse it [RECOMMENDED]** — The claim dict has expense_date as a string, so we need to parse it to compare as dates.
- C. Expect the caller to pass a date object
- D. Other (please describe)

[Answer]: B

### 6. If earlier_claims is empty (no previous claims), should the duplicate check still appear in the checks list?

**Options:**
- **A. Yes, with passed=True (no duplicate found) [RECOMMENDED]** — All three checks should always appear in the result, as the tests expect exactly three checks.
- B. No, omit the check if there's nothing to compare
- C. Include it but mark it as "not applicable"
- D. Other (please describe)

[Answer]: A

## Assumptions

1. **Date parsing:** The claim's `expense_date` arrives as a string in "YYYY-MM-DD" format and needs to be parsed to a `datetime.date` object for comparison.

2. **Date comparison:** The age calculation is `(today - expense_date).days`, and "at most 30 days" means the difference can be 0 to 30 days (inclusive).

3. **Vendor normalization:** "Ignoring capitals and extra spaces" means converting to lowercase and collapsing multiple spaces to single spaces, then stripping leading/trailing spaces.

4. **Check order:** The three checks appear in the checks list in the order specified: FIN-001, FIN-003, FIN-008.

5. **Decision priority:** If multiple rules fail, the decision is based on the first failure in this order: FIN-008 (duplicate) takes priority over FIN-003 (deadline), which takes priority over FIN-001 (meal limit).

6. **Manager review cases:** Any of these sends the claim to manager_review: amount over the limit, grade not in the meal_limit dict, grade is an empty string.
