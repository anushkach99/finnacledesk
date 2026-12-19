# Test Report - Module 3a

## Summary
All tests pass. The `get_my_expense_claims` tool correctly returns only the asker's claims, sorted newest first, with no input parameters.

## Test Results

### 1. Module 3a Unit Tests
**Command:** `uv run pytest tests/test_module3a.py`

**Output:**
```
.......                                                                  [100%]
7 passed in 17.78s
```

**Result:** ✓ All 7 tests passed (the locked tests include 6 required tests plus 1 extra for the tool's existence check).

### 2. E017 Claims Check
**Command:** `uv run tools_check.py --as E017`

**Output:**
```
Claims for E017: 1
[
  {
    "claim_id": "EXP-0033",
    "employee_id": "E017",
    "expense_date": "2026-12-07",
    "vendor": "The Bay Leaf",
    "category": "client_entertainment",
    "amount": 4200,
    "status": "pending",
    "decided_by": "",
    "submitted_on": "2026-12-08"
  }
]
```

**Result:** ✓ Lists only EXP-0033 for E017. No other employee's claims are shown. Amount is a whole number (4200), dates are YYYY-MM-DD format.

### 3. E012 Claims Check
**Command:** `uv run tools_check.py --as E012`

**Output:**
```
Claims for E012: 2
[
  {
    "claim_id": "EXP-0031",
    "employee_id": "E012",
    "expense_date": "2026-12-02",
    "vendor": "Cafe Aroma",
    "category": "meal",
    "amount": 1840,
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-12-02"
  },
  {
    "claim_id": "EXP-0027",
    "employee_id": "E012",
    "expense_date": "2026-11-20",
    "vendor": "Chai Point",
    "category": "meal",
    "amount": 420,
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-11-21"
  }
]
```

**Result:** ✓ Lists only E012's two claims. They come newest first: EXP-0031 (submitted 2026-12-02) before EXP-0027 (submitted 2026-11-21). All fields present.

### 4. Code Quality Checks
**Command:** `uv run check.py`

**Output:**
```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Result:** ✓ Every line passed. The system still works end-to-end.

## What Works

1. **Employee isolation:** E017 sees only EXP-0033, E012 sees only their two claims. The tool reads `asker_id` from meta, never from model arguments.

2. **Correct sorting:** Claims come newest first by `submitted_on` date.

3. **All fields returned:** Each claim has all 9 CSV fields (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on).

4. **Proper data types:** Amounts are whole numbers, dates are YYYY-MM-DD strings.

5. **Empty result for unknown employee:** The test `test_an_unknown_employee_gets_no_claims` passes, confirming E999 gets `[]`.

6. **No inputs:** The tool's schema has no properties, so the AI model cannot name an employee.

7. **Error on missing asker:** The test `test_a_call_with_no_asker_is_refused` passes, confirming the tool refuses requests with no asker_id.
