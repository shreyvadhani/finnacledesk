# Code Generation Plan: Module 3a

## Steps

### Step 1: Add the empty input model
- [x] Add `GetMyExpenseClaimsInput` Pydantic model class with no fields (inherits from `BaseModel`, body has only `pass`)
- [x] This enforces that the tool accepts no arguments

### Step 2: Write the tool function signature and decorator
- [x] Add `@mcp.tool()` decorator
- [x] Define function `get_my_expense_claims(ctx: Context) -> str:`
- [x] Add docstring describing what the tool returns, field formats (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input

### Step 3: Read and validate the asker
- [x] Use `asker_id = getattr(ctx.request_context.meta, "asker_id", None)` to read who is asking
- [x] If `asker_id is None`, raise `ValueError("No asker provided in request metadata")`
- [x] Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`

### Step 4: Read and filter the expense claims CSV
- [x] Import `csv` and `Path` at the top of the file
- [x] Open `data/expense_claims.csv` using `Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Use `csv.DictReader` to read the CSV
- [x] Filter rows where `row["employee_id"] == asker_id` into a list

### Step 5: Sort claims newest first
- [x] Sort the filtered claims by `submitted_on` field in descending order
- [x] Use `sorted(claims, key=lambda c: c["submitted_on"], reverse=True)`

### Step 6: Return the result as JSON
- [x] Convert the sorted list to JSON with `json.dumps(claims, ensure_ascii=False)`
- [x] Return the JSON string

### Step 7: Run all tests and verification
- [x] Run `uv run pytest tests/test_module3a.py` and confirm all tests pass
- [x] Run `uv run tools_check.py --as E017` and verify it shows only EXP-0033
- [x] Run `uv run tools_check.py --as E012` and verify it shows only EXP-0031 and EXP-0027
- [x] Run `uv run check.py` and confirm all checks pass
