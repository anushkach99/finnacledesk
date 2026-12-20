# Code Generation Plan: Module 5

## Step 1: Import the required modules
- [x] At the top of `links.py`, add imports for `hmac`, `hashlib`, and `re` (for token validation)

## Step 2: Implement sign()
- [x] Write `sign(payload, key)` to compute HMAC-SHA256:
  - Encode the payload as UTF-8
  - Use `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
  - Return `.hexdigest()` (64 lower-case hex characters)

## Step 3: Implement make_token()
- [x] Write `make_token(claim_id, decision, expires_at, key)`:
  - Join the first three parts with dots: `f"{claim_id}.{decision}.{expires_at}"`
  - Call `sign()` on this payload with the key
  - Return the payload with the signature appended: `f"{payload}.{signature}"`

## Step 4: Implement check_token() — form validation
- [x] Split the token by dots; if it doesn't have exactly 4 parts, return `("invalid", "", "")`
- [x] Extract claim_id, decision, expiry_str, and sig from the parts
- [x] Validate claim_id matches the pattern `^EXP-\d+$` using `re.match()`; if not, return invalid
- [x] Validate decision is exactly "approve" or "reject"; if not, return invalid
- [x] Validate expiry_str is 1-12 digits using `re.match(r'^\d{1,12}$')`; if not, return invalid
- [x] Validate sig is exactly 64 hex characters using `re.match(r'^[0-9a-f]{64}$')`; if not, return invalid
- [x] Convert expiry_str to an integer

## Step 5: Implement check_token() — signature validation
- [x] Recompute the expected signature by calling `sign(f"{claim_id}.{decision}.{expiry_str}", key)`
- [x] Compare using `hmac.compare_digest(sig, expected_sig)` (never `==`)
- [x] If they don't match, return `("invalid", "", "")`

## Step 6: Implement check_token() — expiry check
- [x] Check if `now >= expires_at` (the expiry moment itself counts as expired)
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise, return `("ok", claim_id, decision)`

## Step 7: Implement record_decision()
- [x] Execute one UPDATE statement: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters: `(new_status, "manager", claim_id)`
- [x] Check `cursor.rowcount`: if it's 1, return `True` (first click); otherwise return `False`
- [x] Do not call `commit()`; the caller owns the transaction

## Step 8: Run the tests
- [x] Run `uv run pytest tests/test_module5.py` and verify all 10 tests pass
- [x] Run `uv run pytest` and verify all earlier tests still pass
- [x] Run `uv run check.py` and verify no errors

## Step 9: Test the terminal commands
- [x] Run `uv run approvals.py list` and verify it shows a waiting claim with links (file RC-10 as E013 if needed)
- [x] Run `uv run approvals.py decide "<approve link>"` and verify it prints "Decision recorded: approved"
- [x] Run the same decide command again and verify it prints "Decision already recorded"
