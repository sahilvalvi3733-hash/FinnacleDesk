# Requirement Verification Questions - Module 5

## Question 1: Token expiry boundary condition
When checking if a token is expired, should a token that expires exactly at `now` (expires_at == now) be considered expired or valid?

A. Expired (now >= expires_at)  
B. Valid (now > expires_at)  
C. Other (please describe)

**Recommended: A** - The test shows `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`, meaning equality counts as expired.

[Answer]: A — Expired when now >= expires_at. Check form and signature BEFORE checking expiry so "invalid" always beats "expired". For "expired", return ("expired", claim_id, decision); for "invalid", return ("invalid", "", "").

---

## Question 2: Claim ID format validation
Should `check_token()` validate that the claim_id follows the pattern `EXP-\d+` (like EXP-0035)?

A. Yes, reject tokens with claim IDs that don't match this pattern  
B. No, accept any non-empty claim_id as long as the signature is valid  
C. Other (please describe)

**Recommended: A** - The docstring says "claim IDs look like EXP-0035" and the test shows this pattern consistently.

[Answer]: A — Validate claim_id matches ^EXP-\d+$ (return ("invalid", "", "") otherwise). Sign the first three parts joined by dots (f"{claim_id}.{decision}.{expires_at}") so changing any part breaks the signature.

---

## Question 3: Decision value validation
Should `check_token()` validate that the decision is exactly "approve" or "reject"?

A. Yes, reject tokens with any other decision value  
B. No, accept any non-empty decision as long as the signature is valid  
C. Other (please describe)

**Recommended: A** - The docstring says "the decision is approve or reject" explicitly.

[Answer]: A — Decision in the token must be strictly "approve" or "reject"; return ("invalid", "", "") otherwise.

---

## Question 4: Empty or whitespace handling
How should `check_token()` handle empty strings, strings with only whitespace, or strings with leading/trailing whitespace?

A. Reject empty/whitespace-only strings as "invalid"  
B. Strip whitespace from the token before processing  
C. Other (please describe)

**Recommended: A** - T22he test `check_token("", KEY, NOW) == ("invalid", "", "")` shows empty strings should be invalid. `approvals.py` strips whitespace before calling us, so we can assume clean input.

[Answer]: A — Reject empty or whitespace-containing tokens as ("invalid", "", ""). Expiry must also be digits only (^\d+$).

---

## Question 5: record_decision transaction semantics
Should `record_decision()` validate that the claim_id exists in the database, or just attempt the UPDATE and return False if no rows match?

A. Just attempt the UPDATE, let the row count determine success  
B. First check if the claim exists, then do the UPDATE  
C. Other (please describe)

**Recommended: A** - The guarded UPDATE with `WHERE claim_id = ? AND status = 'manager_review'` naturally returns 0 rows if the claim doesn't exist or isn't waiting. Simpler and avoids race conditions.

[Answer]: A — Run one guarded UPDATE: UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review', with NO separate SELECT first, and return cur.rowcount == 1. Never call conn.commit() inside record_decision() (approvals.py owns the transaction).

---

## Question 6: Signature comparison timing safety
The rules require `hmac.compare_digest()` for signature comparison. Should this be the ONLY comparison used, with no early validation that could leak timing information?

A. Yes, use compare_digest exclusively for signature comparison, avoid any early checks on signature format  
B. We can check signature length/format first (e.g., is it 64 hex chars), then use compare_digest for the actual comparison  
C. Other (please describe)

**Recommended: B** - Checking that the signature is 64 hex characters before comparing doesn't reveal anything about the correct signature. This catches malformed tokens early. The timing-safe comparison is for comparing two valid-looking signatures.

[Answer]: B — Verify the signature is 64 lowercase hex characters (^[0-9a-f]{64}$), then compare against sign(payload, key) using hmac.compare_digest (never ==). Never print, log, or commit data/approval.key (keep it in .gitignore), and no extra test files are needed beyond tests/test_module5.py.

---

## Assumptions

1. **Token format is strict**: The token must have exactly 4 parts separated by dots: `claim_id.decision.expiry.signature`. Any deviation (fewer or more parts) is "invalid".

2. **Expiry is a Unix timestamp**: The expiry is seconds since 1970-01-01 00:00:00 UTC, stored as an integer.

3. **Signature is lowercase hex**: The signature is HMAC-SHA256 output as 64 lowercase hexadecimal characters (0-9, a-f).

4. **UTF-8 encoding for HMAC**: The payload string is encoded as UTF-8 before computing the HMAC.

5. **No logging in links.py**: The four functions are pure logic with no side effects except the database UPDATE in `record_decision()`.

6. **Thread safety**: The guarded UPDATE in `record_decision()` is atomic at the SQL level. Multiple simultaneous calls will be serialized by the database, and only one will succeed.
