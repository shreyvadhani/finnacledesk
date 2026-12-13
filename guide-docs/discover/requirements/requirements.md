# Requirements: Module 3a - Employee Expense Claims Tool

## Goal
Add a tool to the MCP server that lets an employee retrieve their own expense claims through the AI desk, with absolute privacy: an employee must never see another employee's claims, regardless of how the question is worded.

## Functional Requirements

### FR-1: Tool returns only the asker's claims
The `get_my_expense_claims` tool returns a JSON list of expense claims belonging only to the employee who is asking. The employee identity comes from the system (request metadata), never from the AI model's arguments.

**How tested:** `test_an_employee_sees_only_their_own_claims` verifies that employee E017 receives only claim EXP-0033, and `test_claims_come_newest_first` verifies that E012 receives only their two claims (EXP-0031, EXP-0027).

### FR-2: Claims sorted newest first
Claims are returned in descending order by submitted_on date, so the most recently submitted claim appears first.

**How tested:** `test_claims_come_newest_first` checks that E012's claims come back as `["EXP-0031", "EXP-0027"]` (submitted 2026-12-02 and 2026-11-21 respectively).

### FR-3: Tool accepts no inputs
The tool's input schema has no fields. The AI model cannot pass an employee ID or any other parameter. This design prevents the model from requesting someone else's data.

**How tested:** `test_the_tool_takes_no_inputs` reads the tool's input schema and confirms `properties` is empty.

### FR-4: Each claim includes all fields
Each claim in the response includes all eight fields from the CSV: claim_id, employee_id, expense_date, vendor, category, amount (in rupees), status, and submitted_on (all dates in YYYY-MM-DD format).

**How tested:** `test_each_claim_has_the_described_fields` checks that all eight fields are present in a returned claim and that expense_date is in YYYY-MM-DD format.

### FR-5: Empty result for unknown employee
If the asker_id doesn't match any claims in the data, the tool returns an empty JSON array `[]`, not an error.

**How tested:** `test_an_unknown_employee_gets_no_claims` calls the tool as employee E999 and expects `[]`.

## Guardrails

### GR-1: Asker identity comes from request metadata only
The tool reads the asker's employee ID from `ctx.request_context.meta.asker_id`, which the desk's `mcp_runtime.py` sets. The AI model never sees this value and cannot influence it.

**How enforced:** The tool uses `getattr(ctx.request_context.meta, "asker_id", None)` to read the asker, and has zero input parameters (enforced by an empty Pydantic model).

### GR-2: Calls without an asker are rejected
If a tool call arrives with no `asker_id` in the metadata, the tool raises an error that includes the word "asker" so the problem is clear.

**How tested:** `test_a_call_with_no_asker_is_refused` calls the tool without metadata and verifies the result is an error containing "asker" (case-insensitive).

### GR-3: No output to stdout
The MCP server communicates over standard output with the desk. The tool logs to standard error only; any output to stdout breaks the connection.

**How enforced:** Use Python's `logging` module with `logger.info()` or `logger.error()`, which the server already configures to write to stderr.

## Out of Scope
- Pagination or limiting the number of claims returned
- Filtering claims by status, date range, or category (the tool returns all of the employee's claims)
- Verifying that the asker_id exists in employees.csv (an unknown employee simply gets an empty list)
