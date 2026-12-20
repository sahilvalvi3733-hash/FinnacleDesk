# Code Generation Plan - Module 5

## Step 1: Import required modules
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib` at the top of `links.py`
- [x] Add `import re` at the top of `links.py` for pattern validation

## Step 2: Implement sign()
- [x] Remove the `raise NotImplementedError` line
- [x] Encode the payload string as UTF-8: `payload.encode('utf-8')`
- [x] Create HMAC object: `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return hexadecimal digest: `h.hexdigest()`
- [x] Verify the output is exactly 64 lowercase hex characters

## Step 3: Implement make_token()
- [x] Remove the `raise NotImplementedError` line
- [x] Build payload string: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return token: `f"{payload}.{signature}"`
- [x] Verify token format has exactly 3 dots

## Step 4: Implement check_token() - structure validation
- [x] Remove the `raise NotImplementedError` line
- [x] Add guard: `if not isinstance(token, str) or not token: return ("invalid", "", "")`
- [x] Split token by dots: `parts = token.split('.')`
- [x] Check for exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Extract: `claim_id, decision, expiry_str, provided_sig = parts`

## Step 5: Implement check_token() - claim_id validation
- [x] Validate claim_id matches pattern `EXP-[0-9]+` using `re.fullmatch()`
- [x] If invalid pattern, return `("invalid", "", "")`

## Step 6: Implement check_token() - decision validation
- [x] Check decision is exactly `"approve"` or `"reject"`
- [x] If not, return `("invalid", "", "")`

## Step 7: Implement check_token() - expiry validation
- [x] Validate expiry_str matches pattern `[0-9]+` using `re.fullmatch()` (digits only)
- [x] If invalid, return `("invalid", "", "")`
- [x] Convert to integer: `expires_at = int(expiry_str)`

## Step 8: Implement check_token() - signature validation
- [x] Validate provided_sig matches pattern `[0-9a-f]{64}` using `re.fullmatch()` (64 hex chars)
- [x] If invalid, return `("invalid", "", "")`
- [x] Compute expected signature: `expected_sig = sign(f"{claim_id}.{decision}.{expires_at}", key)`
- [x] Compare using `hmac.compare_digest(provided_sig, expected_sig)`
- [x] If mismatch, return `("invalid", "", "")`

## Step 9: Implement check_token() - expiry check
- [x] Check if `now >= expires_at`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise, return `("ok", claim_id, decision)`

## Step 10: Implement record_decision()
- [x] Remove the `raise NotImplementedError` line
- [x] Execute UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters: `(new_status, claim_id)`
- [x] Get row count from cursor: `cursor.rowcount`
- [x] Return `True` if rowcount is 1, `False` otherwise
- [x] Do NOT call `conn.commit()`

## Step 11: Run unit tests
- [x] Execute `uv run pytest tests/test_module5.py`
- [x] Verify all 8 tests pass
- [x] Record the summary line with pass count

**Result:** `9 passed in 0.06s`

## Step 12: Run regression tests
- [x] Execute `uv run pytest`
- [x] Verify all tests from earlier modules still pass
- [x] Record the total pass count

**Result:** `59 passed in 27.81s`

## Step 13: Run integration tests
- [x] Execute `uv run approvals.py list`
- [x] Verify a waiting claim appears with Approve and Reject links
- [x] Copy one of the links for the next step

**Result:** `1 claim(s) waiting for the manager: EXP-0037  Rohan Gupta (E012)` with Approve and Reject links

## Step 14: Run end-to-end decision test
- [x] Execute `uv run approvals.py decide "<approve_link>"`
- [x] Verify output is "Decision recorded: approved"
- [x] Execute the same command again
- [x] Verify output is "Decision already recorded"

**Result:** First run: `Decision recorded: approved`, Second run: `Decision already recorded: approved. Nothing was changed.`

## Step 15: Run code style check
- [x] Execute `uv run check.py`
- [x] Verify every line shows PASS
- [x] Record the output

**Result:** `Results: 9/9 checks passed` - All checks passed!
