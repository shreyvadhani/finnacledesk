# Requirements: Module 5 — Signed Links and "First Click Wins"

## Goal
Enable the manager to approve or reject claims by opening a signed link and pressing Confirm. The link cannot be forged or altered, and only the first decision counts, even if two clicks arrive at the same moment.

## Functional Requirements

### FR1: HMAC-SHA256 Signature
Each approval link carries an HMAC-SHA256 signature (64 lowercase hex characters) made with a secret key that only the desk holds. The signature is computed over the claim ID, decision (approve or reject), and expiry timestamp joined by dots.

**How it's enforced:** The `sign()` function uses Python's `hmac` module with `hashlib.sha256` and returns the signature as lowercase hex. The `make_token()` function creates a token in the format `claim_id.decision.expires_at.signature`.

**How it's tested:** `test_the_signature_is_hmac_sha256_in_hex()` verifies that the signature matches the expected HMAC output for a known payload and key, and that different inputs or keys produce different signatures.

### FR2: Token Validation
A token is valid only if: (1) it matches the format `EXP-\d+.(approve|reject).\d{1,12}.[0-9a-f]{64}`, (2) the signature matches when recomputed, and (3) the current time is before the expiry timestamp. Any changed character makes the token invalid.

**How it's enforced:** The `check_token()` function validates format, decision values (lowercase "approve" or "reject" only), signature (using `hmac.compare_digest` to prevent timing attacks), and expiry (token is expired when `now >= expires_at`). It returns `("invalid", "", "")` for wrong form or signature, `("expired", claim_id, decision)` when expired, or `("ok", claim_id, decision)` when valid.

**How it's tested:** `test_a_good_link_works()` confirms a valid token passes. `test_a_changed_letter_is_refused()` verifies that altering any part of the token (signature, decision, claim ID, expiry) results in "invalid". `test_a_link_signed_with_another_key_is_refused()` confirms keys must match. `test_an_expired_link_is_refused()` checks expiry logic (at or after). `test_a_badly_formed_token_is_refused()` tests malformed inputs.

### FR3: First Click Wins
Only the first decision is recorded. If the manager clicks Approve twice, or Approve then Reject, the second click changes nothing, even if both clicks happen simultaneously.

**How it's enforced:** The `record_decision()` function executes one SQL UPDATE with a WHERE clause that includes `status = 'manager_review'`. The statement only changes a row if its status is still waiting. The row count (0 or 1) tells whether this click was first. No separate read-then-write; the database's transaction isolation prevents race conditions.

**How it's tested:** `test_the_first_click_records_the_decision()` verifies the first call returns True and updates the status and decided_by. `test_a_second_click_changes_nothing()` confirms the second call returns False and the status remains unchanged. `test_a_claim_that_is_not_waiting_is_never_changed()` ensures claims not in "manager_review" status are never modified.

## Guardrails

### G1: Timing Attacks Are Prevented
Comparing two signatures with `==` can leak information: the time taken reveals how many characters matched. An attacker could use this to guess the signature byte by byte.

**How it's enforced:** The `check_token()` function uses `hmac.compare_digest()` to compare signatures. This function runs in constant time regardless of where the first difference occurs.

**How it's tested:** Code review will confirm `hmac.compare_digest` is used. The tests in `test_a_changed_letter_is_refused()` verify signature mismatches are caught.

### G2: The Secret Key Never Leaves approvals.py
The signing key in `data/approval.key` must never be printed, logged, committed to version control, or passed outside the approval system.

**How it's enforced:** The key is loaded in `approvals.py` and passed to our functions as bytes. We never print, log, or store it. The file `data/approval.key` is already in `.gitignore`.

**How it's tested:** Code review confirms no print or logging statements mention the key. The Finish checklist includes a grep command that searches staged files for key patterns and confirms nothing is found. `git check-ignore data/approval.key` confirms the file is excluded.

### G3: Race Conditions Cannot Bypass "First Click Wins"
Two simultaneous clicks must not both succeed. The database enforces atomicity: only one UPDATE can match the WHERE condition.

**How it's enforced:** The `record_decision()` function runs inside a transaction controlled by the caller (`approvals.py`). The UPDATE's WHERE clause includes `status = 'manager_review'`, so only one click can change the status from "manager_review" to approved/rejected. The second UPDATE finds status is already changed and matches zero rows.

**How it's tested:** `test_a_second_click_changes_nothing()` simulates two calls and confirms only the first succeeds. The function does not commit, leaving transaction control to the caller.

## What We Will Not Do
- We will not add logging to `links.py`; logging happens in `approvals.py`.
- We will not change the token format or add versioning; the format is specified in the docstrings.
- We will not modify the given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`).
- We will not handle claims that have already been decided; `approvals.py` checks this before calling our functions.
