# Execution Plan: Module 4

## Files to change

### 1. `claim_rules.py`
Fill in the `decide_claim()` function body (currently raises `NotImplementedError`). Add a helper function `_normalize_vendor()` to normalize vendor names to uppercase with collapsed spaces. The implementation will:
- Build a set of (normalized_vendor, date) pairs from earlier_claims for O(1) duplicate lookup
- Check FIN-001: compare claim amount against the grade's meal limit from rules
- Check FIN-003: parse expense_date to datetime.date, calculate age in days, compare against max_age_days
- Check FIN-008: normalize the claim's vendor and check if (normalized_vendor, expense_date) is in the duplicate set
- Return the decision dict with decision, decided_by, and checks list

## Tests to run
- `uv run pytest tests/test_module4.py` — the 11 locked tests that define the exact behavior
- `uv run pytest` — verify all earlier modules' tests still pass
- `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` — end-to-end test expecting AUTO-001 approval
- `uv run check.py` — code quality checks

## What will not be done
- No changes to any other files (`claim_decision.py`, `receipt_reader.py`, `claims_store.py`, `handler.py` remain as given)
- No changes to `tests/test_module4.py` (locked test file)
- No new features beyond the three rules (the desk's AUTO-001 guardrails are already in claim_decision.py)
- No configuration or data file changes (rule_card.csv and employees.csv are inputs, not outputs)

## Scope
One function implementation in one file. The module teaches that security-sensitive decisions must be made in code that cannot be fooled, so the focus is entirely on the pure Python decision logic with no AI, no database, and no side effects.
