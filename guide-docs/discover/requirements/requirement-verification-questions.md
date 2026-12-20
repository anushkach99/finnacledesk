# Requirement Verification Questions: Module 5

## Question 1: Signature algorithm details
The docstring for `sign()` says to return HMAC-SHA256 as 64 lower-case hexadecimal characters. Should we:

A. Use `hmac.new(key, payload.encode('utf-8'), hashlib.sha256).hexdigest()` **(Recommended)**
B. Use `hmac.new(key, payload.encode('utf-8'), hashlib.sha256).digest()` and then convert to hex
C. Use a different encoding for the payload (like latin-1)
D. Other (please describe)

**Why A:** The `hexdigest()` method directly returns the signature as lower-case hex characters, matching the docstring's requirement exactly.

[Answer]:A

---

## Question 2: Token validation - which checks come first?
When `check_token()` validates a token, it must check the form, the signature, and the expiry. Should we:

A. Check form first, then signature, then expiry **(Recommended)**
B. Check signature first, then form, then expiry
C. Check expiry first, then form, then signature
D. Other (please describe)

**Why A:** Reject badly-formed tokens quickly before doing expensive cryptographic work. Check the signature before trusting the expiry value.

[Answer]:A

---

## Question 3: Claim ID validation
The tests show claim IDs like `EXP-0035`. Should `check_token()` validate the claim ID format strictly?

A. Yes, reject tokens where the claim ID doesn't match the pattern `EXP-\d+` **(Recommended)**
B. No, accept any non-empty claim ID
C. Yes, but also accept other patterns like `RC-\d+`
D. Other (please describe)

**Why A:** The docstring says "claim IDs look like EXP-0035", and the test pattern shows `EXP-\d+`. Being strict prevents accepting malformed tokens.

[Answer]:A

---

## Question 4: Decision validation
The docstring says the decision must be "approve or reject". Should we:

A. Accept only exactly "approve" or "reject" (lower-case) **(Recommended)**
B. Accept case-insensitive variants like "Approve", "REJECT"
C. Accept shortened forms like "app", "rej"
D. Other (please describe)

**Why A:** The tests use "approve" and "reject" in lower-case. Being strict matches the test expectations and prevents confusion.

[Answer]:A

---

## Question 5: Expiry timestamp validation
The expiry is "seconds since 1970, UTC". Should we:

A. Accept any string of 1-12 digits, as the test pattern shows **(Recommended)**
B. Also validate that the number is reasonable (e.g., not in the past before 2000)
C. Accept negative numbers
D. Other (please describe)

**Why A:** The test pattern explicitly allows 1-12 digits: `\d{1,12}`. We check if it's expired separately, so we don't need extra range validation.

[Answer]:A

---

## Assumptions

1. **The key is always 32 bytes:** `approvals.py` creates it with `secrets.token_bytes(32)`, and the test uses `b"k" * 32`.

2. **The signature is always 64 hex characters:** HMAC-SHA256 produces 32 bytes, which becomes 64 hex characters.

3. **record_decision() is called inside a transaction:** The docstring says "approvals.py runs this inside its own transaction", so we don't call `BEGIN` or `COMMIT`.

4. **The WHERE clause is the guard:** We use `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'` and check `cursor.rowcount` to see if exactly one row changed.

5. **Expiry comparison uses >=:** A link expires when `now >= expires_at` (the expiry moment itself is considered expired).

6. **Empty strings for invalid tokens:** When `check_token()` returns `("invalid", "", "")`, both claim_id and decision are empty strings, as the test expects.
