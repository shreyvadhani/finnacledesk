# Requirement Verification Questions: Module 3a

Please answer each question by writing your choice (A, B, C, D, or Other) on the `[Answer]:` line.

---

## Question 1: Sorting order for claims
When multiple claims exist for one employee, how should they be ordered?

**Options:**
A. Oldest expense_date first (ascending by expense_date)
B. Newest expense_date first (descending by expense_date)
C. Newest submitted_on first (descending by submitted_on)
D. By claim_id alphabetically

**Recommended:** C - Newest submitted_on first, because employees typically care about their most recently submitted claims, and submitted_on is the timestamp that marks when the claim entered the system.

**Why:** The module says "newest first" and the test expects `["EXP-0031", "EXP-0027"]` for E012. Looking at the data: EXP-0031 was submitted on 2026-12-02 and EXP-0027 on 2026-11-21, so this is descending by submitted_on.

[Answer]: C

---

## Question 2: Error message when asker_id is missing
When a tool call arrives with no asker_id in the metadata, what should the error say?

**Options:**
A. "Missing asker_id"
B. "Authentication required"
C. "No asker provided in request metadata"
D. "Unauthorized access"

**Recommended:** C - Clear and specific, tells a developer exactly what went wrong.

**Why:** The test checks that the error message contains "asker" (case-insensitive). Option C is explicit and helps with debugging.

[Answer]: C

---

## Question 3: Return value when employee has no claims
When an employee exists but has no expense claims, what should the tool return?

**Options:**
A. An empty JSON array `[]`
B. A JSON object with a message: `{"claims": [], "message": "No claims found"}`
C. An error
D. `null`

**Recommended:** A - An empty JSON array, consistent with how search results work.

**Why:** The test `test_an_unknown_employee_gets_no_claims` expects `[]` for employee E999. This keeps the interface simple: always return a list of claims, even if empty.

[Answer]: A

---

## Question 4: Fields included in each claim
Which fields from expense_claims.csv should be included in the JSON response?

**Options:**
A. All fields from the CSV exactly as they are
B. Only claim_id, employee_id, expense_date, amount, status
C. All fields except decided_by (since it may reveal who approved/rejected)
D. All fields, but rename amount to amount_rupees for clarity

**Recommended:** A - All fields as they are.

**Why:** The test `test_each_claim_has_the_described_fields` checks for all 8 fields: claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on. Keeping all fields gives the AI model full context to answer questions like "Where did I spend on 2026-12-07?" (needs vendor).

[Answer]: A

---

## Question 5: What happens if expense_claims.csv is missing or unreadable?
How should the tool behave if it cannot read the data file?

**Options:**
A. Return an empty list `[]`
B. Raise an exception that the MCP framework will convert to an error result
C. Log the error to stderr and return `[]`
D. Return an error JSON: `{"error": "Data unavailable"}`

**Recommended:** B - Raise an exception.

**Why:** A missing data file is a system error, not a "no results" case. Raising an exception makes the problem visible immediately so it can be fixed. The MCP framework will handle it and return an error to the caller.

[Answer]: B

---

## Assumptions I'm making

1. **CSV file location:** The expense claims are in `data/expense_claims.csv` relative to the project root (same pattern as the existing employees.csv).

2. **Date format in CSV:** The CSV already has dates in YYYY-MM-DD format, so no parsing or conversion is needed.

3. **Employee validation:** We don't need to verify that the asker_id exists in employees.csv. If an employee isn't in the claims file, they just get an empty list.

4. **Currency assumption:** All amounts are in Indian rupees (the description should state this for the AI model).

5. **Tool naming:** The tool name is exactly `get_my_expense_claims` (with underscores), matching the test's `TOOL` constant.

6. **No pagination:** The tool returns all claims for the employee, with no limit or pagination parameters (keeping it simple as requested: no inputs at all).

Please review these questions and assumptions. Write your answer choice on each `[Answer]:` line, or add "Other (please describe)" if none of the options fit.
