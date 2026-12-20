# Requirements - Module 5: Signed Approval Links

## Goal
Implement four security-critical functions in `links.py` that enable managers to approve or reject expense claims through tamper-proof links. Each link carries a cryptographic signature that prevents forgery, and decisions are recorded exactly once even under concurrent access.

## Functional Requirements

### FR1: HMAC-SHA256 signature generation
`sign(payload, key)` computes HMAC-SHA256 of the payload string (UTF-8 encoded) using the given key, returning exactly 64 lowercase hexadecimal characters.

**Test:** `sign("EXP-0035.approve.1800172800", KEY)` returns `"c4cc7040613084bd8ff103de8d4a19e38484fc1427fd9ca78c7308e21764bf9c"` and different payloads or keys produce different signatures.

### FR2: Token creation
`make_token(claim_id, decision, expires_at, key)` assembles a token in the format `claim_id.decision.expires_at.signature` where the signature is the HMAC-SHA256 of the first three parts joined by dots.

**Test:** `make_token("EXP-0035", "approve", LATER, KEY)` returns a string starting with `"EXP-0035.approve."` followed by the expiry and signature, with exactly 3 dots total.

### FR3: Token validation with signature verification
`check_token(token, key, now)` validates the token's structure, signature, and expiry, returning `(outcome, claim_id, decision)`:
- **"invalid"** when: wrong number of parts, claim_id doesn't match `^EXP-\d+$`, decision isn't "approve" or "reject", expiry isn't digits only, signature isn't 64 hex chars, or signature doesn't match. Returns `("invalid", "", "")`.
- **"expired"** when: signature is valid but `now >= expires_at`. Returns `("expired", claim_id, decision)`.
- **"ok"** when: all checks pass. Returns `("ok", claim_id, decision)`.

Signatures are compared using `hmac.compare_digest()` to prevent timing attacks.

**Test:** A good token returns `("ok", "EXP-0035", "approve")`. Changing any character in the token (claim ID, decision, expiry, or signature) returns `("invalid", "", "")`. A token signed with a different key is invalid. A token where `now >= expires_at` returns `("expired", claim_id, decision)`.

### FR4: Race-condition-safe decision recording
`record_decision(conn, claim_id, new_status)` updates the claim's status to `new_status` and sets `decided_by` to `'manager'` **only if** the claim's status is currently `'manager_review'`. Uses a single guarded UPDATE with no prior SELECT. Returns `True` if the UPDATE changed a row (this click was first), `False` otherwise (already decided or not waiting). Does not commit; the caller manages the transaction.

**Test:** First call with `"approved"` returns `True` and sets status to `"approved"` with `decided_by = "manager"`. Second call with `"rejected"` returns `False` and changes nothing. A claim with status `"refused"` is never changed.

## Guardrails

### G1: Tamper-proof links
**What must never happen:** A forged or altered link must never be accepted as valid.

**How code enforces it:** Every token carries an HMAC-SHA256 signature covering the claim ID, decision, and expiry. Changing even one character breaks the signature. The signature is computed with a 32-byte secret key stored in `data/approval.key` (never logged, printed, or committed; already in `.gitignore`). Only code with access to this key can create valid signatures. `check_token()` recomputes the signature and compares it with `hmac.compare_digest()` to prevent timing attacks that could reveal partial signature matches.

### G2: First decision wins
**What must never happen:** A claim decided once must never change status due to a second click, even if two clicks arrive simultaneously.

**How code enforces it:** `record_decision()` uses a single atomic SQL UPDATE with a WHERE clause that includes `status = 'manager_review'`. The UPDATE either changes 1 row (if status was `'manager_review'`) or 0 rows (if already decided or not waiting). The database serializes concurrent UPDATEs on the same row, so even if two clicks happen at the same instant, only the first will find `status = 'manager_review'` and succeed. The row count definitively reports whether this call was first.

### G3: Expired links are refused
**What must never happen:** An expired link must never record a decision.

**How code enforces it:** `check_token()` compares the token's expiry timestamp against the current time. If `now >= expires_at`, it returns `"expired"` and the calling code (`approvals.py`) refuses the action before `record_decision()` is ever called. The expiry check happens after signature validation, so "invalid" always beats "expired".

## Testing

Each requirement maps to one or more tests in `tests/test_module5.py` (locked, do not modify):

- **FR1 & G1:** `test_the_signature_is_hmac_sha256_in_hex()` verifies the signature format and that different payloads/keys produce different signatures.
- **FR2:** `test_a_good_link_works()` verifies token format and successful validation.
- **FR3 & G1:** `test_a_changed_letter_is_refused()`, `test_a_link_signed_with_another_key_is_refused()`, `test_a_badly_formed_token_is_refused()` verify tamper detection.
- **FR3 & G3:** `test_an_expired_link_is_refused()` verifies expiry enforcement.
- **FR4 & G2:** `test_the_first_click_records_the_decision()`, `test_a_second_click_changes_nothing()`, `test_a_claim_that_is_not_waiting_is_never_changed()` verify race-condition-safe decision recording.

All tests must pass with `uv run pytest tests/test_module5.py`. Integration testing uses `uv run approvals.py list` and `uv run approvals.py decide "<link>"` to verify end-to-end behavior. `uv run check.py` verifies code style.
