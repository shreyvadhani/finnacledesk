# Code Generation Plan: Module 5

## Implementation Steps

### Step 1: Add imports to links.py
- [x] Add `import hmac` at the top of the file
- [x] Add `import hashlib` at the top of the file
- [x] Add `import re` at the top of the file for token pattern matching

### Step 2: Implement sign()
- [x] Encode the payload string to UTF-8 bytes using `.encode('utf-8')`
- [x] Create an HMAC object using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the hexadecimal digest using `.hexdigest()` (automatically lowercase)

### Step 3: Implement make_token()
- [x] Build the payload by joining claim_id, decision, and str(expires_at) with dots
- [x] Call `sign(payload, key)` to get the signature
- [x] Return `f"{payload}.{signature}"`

### Step 4: Implement check_token()
- [x] Use regex pattern to match the token format: `r"^(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})$"`
- [x] If regex doesn't match, return `("invalid", "", "")`
- [x] Extract claim_id, decision, expiry_str, and provided_signature from the regex groups
- [x] Convert expiry_str to int
- [x] Rebuild the payload as `f"{claim_id}.{decision}.{expiry_str}"`
- [x] Compute the expected signature using `sign(payload, key)`
- [x] Compare signatures using `hmac.compare_digest(expected_signature, provided_signature)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Check if `now >= int(expiry_str)`; if so, return `("expired", claim_id, decision)`
- [x] Return `("ok", claim_id, decision)`

### Step 5: Implement record_decision()
- [x] Create a cursor from the connection
- [x] Execute: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters: `(new_status, claim_id)`
- [x] Get the row count from `cursor.rowcount`
- [x] Return `True` if `rowcount == 1`, else `False`
- [x] Do not call `commit()`

### Step 6: Run tests and verify
- [x] Run `uv run pytest tests/test_module5.py` and confirm all pass
- [x] Run `uv run pytest` and confirm all tests pass including earlier modules
- [x] Run `uv run approvals.py list` to see a waiting claim with links
- [x] Run `uv run approvals.py decide "<approve_link>"` twice and verify first prints "recorded", second prints "already recorded"
- [x] Run `uv run check.py` and confirm all checks pass
