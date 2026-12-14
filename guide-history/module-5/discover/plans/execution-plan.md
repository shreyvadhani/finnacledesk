# Execution Plan: Module 5

## Files to Change

### 1. `links.py`
Fill in four functions in order:

1. **`sign(payload: str, key: bytes) -> str`**
   - Import `hmac` and `hashlib` at the top of the file
   - Encode the payload as UTF-8
   - Compute HMAC-SHA256 with the key
   - Return as lowercase hexadecimal (64 characters)

2. **`make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`**
   - Build the payload by joining claim_id, decision, and expires_at with dots
   - Call `sign()` to compute the signature
   - Return `payload.signature`

3. **`check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`**
   - Validate the token format using a regex or manual parsing
   - Check that the claim ID matches `EXP-\d+`, decision is "approve" or "reject", expiry is digits, signature is 64 hex chars
   - If format is wrong, return `("invalid", "", "")`
   - Recompute the signature and compare with `hmac.compare_digest`
   - If signature doesn't match, return `("invalid", "", "")`
   - Check if `now >= expires_at`; if so, return `("expired", claim_id, decision)`
   - Otherwise return `("ok", claim_id, decision)`

4. **`record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`**
   - Execute one UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
   - Use the connection's cursor to get `rowcount`
   - Return `True` if `rowcount == 1`, else `False`
   - Do not call `commit()`

## Tests to Run

1. **`uv run pytest tests/test_module5.py`** — The locked tests for this module
2. **`uv run pytest`** — All tests, including earlier modules
3. **`uv run approvals.py list`** — Show waiting claims with their links
4. **`uv run approvals.py decide "<link>"`** — Test deciding a claim twice
5. **`uv run check.py`** — Linting and type checks

## What We Will Not Do

- We will not modify `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (they are given and locked)
- We will not add logging to `links.py` (logging belongs in `approvals.py`)
- We will not change the token format or add new parameters
- We will not add error handling beyond what the docstrings specify (exceptions propagate to the caller)
- We will not test through the web UI in this module (terminal commands are sufficient)
