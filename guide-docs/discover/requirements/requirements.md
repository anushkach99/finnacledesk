# Requirements: Module 5 — Signed Links and First Click Wins

## Goal
Implement four functions in `links.py` that create and validate cryptographically-signed approval links, and record the manager's decision exactly once, even if the link is clicked multiple times or at the same moment.

## Functional Requirements

### FR1: Create a cryptographic signature
`sign(payload, key)` creates an HMAC-SHA256 signature of the payload string using the secret key, and returns it as 64 lower-case hexadecimal characters.

**How it will be tested:** The test `test_the_signature_is_hmac_sha256_in_hex()` calls `sign()` with a known payload and key, and checks that the result is the expected 64-character hex string. It also checks that different payloads or keys produce different signatures, and that every character is a hex digit (0-9, a-f).

### FR2: Make a signed token
`make_token(claim_id, decision, expires_at, key)` builds a token in the form `claim_id.decision.expires_at.signature`, where the signature is the result of calling `sign()` on the first three parts joined by dots.

**How it will be tested:** The test `test_a_good_link_works()` calls `make_token()` and checks that the result has exactly three dots, starts with the claim ID, and can be validated by `check_token()`.

### FR3: Validate token form and signature
`check_token(token, key, now)` parses the token and checks:
1. **Form:** The token has exactly four parts (three dots). The claim ID matches `EXP-\d+`. The decision is exactly "approve" or "reject". The expiry is 1-12 digits. The signature is exactly 64 hex characters (0-9, a-f).
2. **Signature:** Recompute the signature of the first three parts and compare it to the token's signature using `hmac.compare_digest()` (never `==`, so the comparison time doesn't reveal how many characters matched). If they don't match, or if the token was signed with a different key, return `("invalid", "", "")`.
3. **Expiry:** If `now >= expires_at`, return `("expired", claim_id, decision)`.

If all checks pass, return `("ok", claim_id, decision)`.

**How it will be tested:** 
- `test_a_good_link_works()` checks that a valid token returns `("ok", ...)`.
- `test_a_changed_letter_is_refused()` changes one character in the claim ID, decision, expiry, or signature, and checks that all variants return `("invalid", "", "")`.
- `test_a_link_signed_with_another_key_is_refused()` creates a token with a different key and checks it's rejected.
- `test_a_badly_formed_token_is_refused()` tries tokens with wrong formats and checks they return `("invalid", "", "")`.
- `test_an_expired_link_is_refused()` creates a token with an expiry in the past or exactly at `now`, and checks both return `("expired", ...)`.

### FR4: Record the decision only once
`record_decision(conn, claim_id, new_status)` updates the claim's status to `new_status` and sets `decided_by` to `"manager"`, but only if the claim's current status is `"manager_review"`. It uses one SQL UPDATE statement with a WHERE clause that includes both conditions: `WHERE claim_id = ? AND status = 'manager_review'`. The statement's row count tells whether this was the first click (1 means it changed a row; 0 means someone already decided). Return `True` if this was the first click, `False` otherwise. Do not commit; the caller manages the transaction.

**How it will be tested:**
- `test_the_first_click_records_the_decision()` calls `record_decision()` for a claim with status `"manager_review"`, checks it returns `True`, and verifies the status changed to `"approved"` and `decided_by` is `"manager"`.
- `test_a_second_click_changes_nothing()` records "approved", then tries to record "rejected", checks the second call returns `False`, and verifies the status is still `"approved"`.
- `test_a_claim_that_is_not_waiting_is_never_changed()` tries to record a decision for a claim with status `"refused"`, checks it returns `False`, and verifies the status stayed `"refused"`.

## Guardrails

### G1: Signatures cannot be forged
The signature is HMAC-SHA256, a cryptographic hash that requires the secret key. Changing even one character in the claim ID, decision, or expiry produces a completely different signature. An attacker who doesn't have the key cannot create a valid signature.

**Enforced by:** Using Python's `hmac.new(key, payload.encode('utf-8'), hashlib.sha256).hexdigest()` to create the signature, and `hmac.compare_digest()` to compare signatures in constant time (so timing attacks don't reveal partial matches).

### G2: The first decision is permanent
Two clicks at the same moment cannot both succeed. The database UPDATE includes `status = 'manager_review'` in its WHERE clause, so only one UPDATE will find a matching row. The row count tells us which call was first.

**Enforced by:** One guarded SQL UPDATE: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'`. No separate SELECT; the WHERE clause is the guard. Checking `cursor.rowcount == 1` tells us if this was the first click.

### G3: The secret key never leaves the system
The key is stored in `data/approval.key`, which is in `.gitignore`, and is never printed, logged, or committed to version control.

**Enforced by:** The key is loaded by `approvals.py` and passed as a parameter to the functions. The functions never print or log it. The finish checklist includes a grep that searches staged files for key patterns, and checks that `data/approval.key` is ignored by git.

## Out of Scope
- Creating or managing the secret key (done by `approvals.py`)
- Storing or retrieving link expiry (done by `approvals.py`)
- Web pages for the manager (done by `approval_pages.py`)
- Filing claims or running the auto-approval checks (done in earlier modules)
