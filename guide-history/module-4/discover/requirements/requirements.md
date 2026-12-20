# Requirements: Module 4 — Claim Decision in Code

## Goal
Implement `decide_claim()` in `claim_rules.py` to automatically decide expense claims using three finance policy rules, in plain Python with no AI calls. The function must approve valid claims, refuse invalid ones, and send unclear cases to a manager for review.

## Functional Requirements

### FR1: Meal limit check (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade. The limits are: Grade 1 = ₹1500, Grade 2 = ₹2000, Grade 3 = ₹2500. A claim exactly at the limit passes. A claim one rupee over the limit fails. If the employee's grade is empty or not found in the rule card, the check fails (we cannot verify an unknown grade).

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

### FR2: Deadline check (FIN-003)
The expense must be at most 30 calendar days old. The age is calculated as `(today - expense_date).days`. An expense exactly 30 days old passes; 31 days old fails. Dates are compared as `datetime.date` objects, never as text strings.

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR3: Duplicate check (FIN-008)
The claim is a duplicate if the employee has an earlier claim with the same vendor and date. Vendors match when normalized: converted to uppercase and with runs of spaces collapsed to one (so "Cafe  Aroma " matches "CAFE AROMA"). Build a set of (normalized_vendor, date) pairs once from earlier_claims, so each check is a single set lookup.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`

### FR4: Decision logic
All three rules are checked in order (FIN-001, FIN-003, FIN-008), and all three checks are always returned. The decision:
- **Refused** with `decided_by` "FIN-008" if duplicate, else "FIN-003" if past deadline (duplicate wins when both fail)
- **Approved** with `decided_by` "AUTO-001" only when all three rules pass
- **Manager review** with `decided_by` "" (empty string) in every other case: over the limit, unknown grade, or any unclear situation

Each check in the returned list includes: `rule_id`, `name`, `checked` (a description of what was compared), and `passed` (True/False).

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_a_duplicate_wins_over_the_deadline`, `test_each_check_says_what_was_compared`

## Guardrails

**G1: Code decides, not AI.** `decide_claim()` is pure Python: no AI call, no file read, no database query, no system clock. Everything it needs arrives as arguments. This makes it impossible for an attacker to fool the decision by printing instructions on a receipt.

**G2: Unsafe means manager review.** Anything not clearly fine goes to `"manager_review"`, never to `"approved"`. This includes claims over the limit, unknown employee grades, and any situation where we cannot verify a rule. A human reviews unclear cases; the system never guesses.

**G3: Refusal rules always stand.** When FIN-003 or FIN-008 refuses a claim (deadline or duplicate), the decision is always `"refused"`, never downgraded to manager review.

**How enforced:** The function signature accepts only the four arguments it needs. No global state, no imports of database or AI modules, no calls to `datetime.now()`. The tests verify this by calling the function directly with test data, and all tests run with no database or API key.

## Testing Strategy
Module 4's locked tests (`tests/test_module4.py`) verify every requirement. They test the three rules individually, the decision logic, and edge cases like exact limits and ties between rules. The tests run in isolation with no database, proving the function is pure. After implementation, `uv run pytest tests/test_module4.py` must pass, and `uv run pytest` must still pass all earlier modules' tests.
