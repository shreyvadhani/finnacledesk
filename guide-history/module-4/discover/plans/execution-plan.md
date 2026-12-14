# Execution Plan: Module 4

## Files to Change

### 1. `claim_rules.py`
**What:** Fill in the `decide_claim()` function body (currently raises `NotImplementedError`).

**Why:** This is the only file that changes in this module. The function implements the three rules: FIN-001 (meal limit check), FIN-003 (deadline check), FIN-008 (duplicate check).

**Changes:**
- Parse the expense_date string to a `datetime.date` object
- Build a set of (normalized_vendor, date) pairs from earlier_claims for fast duplicate lookup
- Implement the three checks in order, recording each check's details
- Return the decision dict with decision, decided_by, and the checks list

## Tests to Run

### 1. Module 4 unit tests
**Command:** `uv run pytest tests/test_module4.py`

**What it tests:** The 11 locked tests cover all three rules, edge cases (exactly at the limit, exactly 30 days old), duplicates, different grades, and the decision logic.

**Success:** All 11 tests pass.

### 2. Full test suite
**Command:** `uv run pytest`

**What it tests:** All tests from Modules 1-4, ensuring the new code doesn't break earlier functionality.

**Success:** All tests pass.

### 3. Integration test with the chat page
**Commands:**
- `uv run ask.py --receipt receipts/RC-14.png --as E012` (reads the receipt and shows what was found)
- `uv run ask.py "Yes, file it" --as E012` (files the claim)

**What it tests:** The `decide_claim()` function integrates correctly with `claim_decision.py`, which calls it, and with the receipt flow. RC-14 is used (not RC-01) to avoid making the student's manual test a duplicate.

**Success:** The second command returns "Approved automatically (AUTO-001)".

### 4. Code quality check
**Command:** `uv run check.py`

**What it tests:** Linting, formatting, type hints (if any), and project style rules.

**Success:** Every line passes.

## What We Will NOT Do

- **No changes to the given files:** `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, `tests/test_module4.py` are given and work correctly. We won't touch them.

- **No new dependencies:** The function uses only Python's standard library (`datetime` for date parsing and comparison).

- **No extra features:** The function implements exactly the three rules in the docstring. Any improvements or additional rules (like checking for negative amounts, or flagging round numbers as suspicious) will be noted at Finish but not built.

- **No changes to the locked test file:** `tests/test_module4.py` is locked. If we want additional tests (for example, testing future-dated expenses), we'd create a new file like `tests/test_module4_extra.py`, but the module's scope is to pass the existing tests, so this is optional.
