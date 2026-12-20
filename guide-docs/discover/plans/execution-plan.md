# Execution Plan: Module 5

## Files to change

### 1. `links.py`
Fill in the four empty functions:
- `sign()`: compute HMAC-SHA256 and return as 64 hex characters
- `make_token()`: join claim_id, decision, and expires_at with dots, compute the signature, and append it
- `check_token()`: parse the token, validate its form, check the signature with `hmac.compare_digest()`, check expiry, and return the outcome
- `record_decision()`: execute one UPDATE with a WHERE clause that includes `status = 'manager_review'`, check the row count, and return True/False

## Tests to run

1. `uv run pytest tests/test_module5.py` — the 10 locked tests that verify each function
2. `uv run pytest` — all tests from earlier modules still pass
3. `uv run approvals.py list` — shows a waiting claim with Approve and Reject links
4. `uv run approvals.py decide "<approve link>"` — records the decision on the first call, refuses on the second
5. `uv run check.py` — the code style and type checks

## What we will not do

- Change any given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- Create or manage the secret key (done by `approvals.py`)
- Build web pages (done by `approval_pages.py`)
- Change the database schema (the claims table already exists)
- Add logging or error messages (the functions return outcomes; the caller handles messages)

## Order of work

1. Implement `sign()` — the building block for the others
2. Implement `make_token()` — uses `sign()`
3. Implement `check_token()` — the most complex function, with form validation, signature check, and expiry check
4. Implement `record_decision()` — the database UPDATE
5. Run all five success criteria tests
