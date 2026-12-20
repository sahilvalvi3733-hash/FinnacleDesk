# Execution Plan - Module 5

## Files to Change

### `links.py` (modify)
Fill in the four empty functions with their implementations:

1. **`sign(payload, key)`** - Use `hmac.new()` with `hashlib.sha256` to compute HMAC-SHA256, return `.hexdigest()` for 64 lowercase hex characters.

2. **`make_token(claim_id, decision, expires_at, key)`** - Build the payload as `f"{claim_id}.{decision}.{expires_at}"`, call `sign(payload, key)`, return `f"{payload}.{signature}"`.

3. **`check_token(token, key, now)`** - Split token by dots, validate each part (claim ID pattern, decision value, expiry digits, signature hex), compute expected signature, compare with `hmac.compare_digest()`, check expiry, return appropriate outcome tuple.

4. **`record_decision(conn, claim_id, new_status)`** - Execute one UPDATE statement with WHERE clause including `status = 'manager_review'`, return `cursor.rowcount == 1`.

## Tests to Run

1. **`uv run pytest tests/test_module5.py`** - Verify all eight unit tests pass (signature format, good link, tamper detection, expiry, first/second click, non-waiting claims).

2. **`uv run pytest`** - Verify no regression in earlier modules' tests.

3. **`uv run approvals.py list`** - Verify integration with the given code (should show waiting claim with links).

4. **`uv run approvals.py decide "<link>"`** - Verify end-to-end decision recording and idempotency.

5. **`uv run check.py`** - Verify code style compliance.

## What We Will Not Do

- **No changes to given files**: `approvals.py`, `approval_pages.py`, and `tests/test_module5.py` remain unchanged.
- **No extra test files**: The locked tests are sufficient; additional tests would be in a separate file per the rules.
- **No logging or printing in `links.py`**: Pure functions with no side effects except the database UPDATE.
- **No key management**: The secret key handling is already complete in `approvals.py`.
- **No web interface work**: The manager pages in `approval_pages.py` are given and working.

## Order of Implementation

1. `sign()` - Foundation for all other functions
2. `make_token()` - Depends on `sign()`
3. `check_token()` - Depends on `sign()`, validates tokens
4. `record_decision()` - Independent, implements race-condition-safe UPDATE

This order allows testing each function as it's completed, with the cryptographic foundation established first.
