# Execution Plan: Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Changes:**
- Create an empty Pydantic model `GetMyExpenseClaimsInput` with no fields (enforces that the tool takes no inputs)
- Add a function `get_my_expense_claims(ctx: Context)` decorated with `@mcp.tool()`
- Inside the function:
  - Read the asker with `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
  - If asker_id is None, raise an error: "No asker provided in request metadata"
  - Log the call to stderr: `logger.info("get_my_expense_claims called by %s", asker_id)`
  - Read `data/expense_claims.csv` using Python's `csv.DictReader`
  - Filter claims where `employee_id == asker_id`
  - Sort by `submitted_on` descending (newest first)
  - Return as JSON string with `json.dumps(..., ensure_ascii=False)`

**Why this file:** The module prompt says "Add one tool to `finnacle_mcp_server/server.py`", and the existing `search_handbook` tool shows the pattern to follow.

## Tests to Write

No new tests. The module provides locked tests in `tests/test_module3a.py` that cover:
- Tool existence
- Privacy (employee sees only their own claims)
- Sorting (newest first by submitted_on)
- Field presence
- No inputs allowed
- Error when asker is missing
- Empty result for unknown employee

## Verification Steps

After writing the code:
1. Run `uv run pytest tests/test_module3a.py` - all tests must pass
2. Run `uv run tools_check.py --as E017` - should list only EXP-0033
3. Run `uv run tools_check.py --as E012` - should list only EXP-0031 and EXP-0027
4. Run `uv run check.py` - all checks must pass

## What We Will Not Do

- Change any other files (mcp_runtime.py, handler.py, tests, data files remain untouched)
- Add pagination or filtering parameters to the tool
- Validate that the asker_id exists in employees.csv
- Create additional test files (the locked tests are sufficient)
- Modify the CSV data files
