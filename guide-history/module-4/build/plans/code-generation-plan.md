# Code Generation Plan: Module 4

## Steps

- [x] **Step 1:** Add the `_normalize_vendor(vendor: str) -> str` helper function above `decide_claim()`. This function takes a vendor name string, converts it to uppercase, strips leading/trailing spaces, and collapses runs of internal spaces to single spaces using `re.sub(r"\s+", " ", vendor.strip()).upper()`.

- [x] **Step 2:** In `decide_claim()`, add the import for `re` at the top of the file (needed for _normalize_vendor).

- [x] **Step 3:** Build the duplicate detection set at the start of `decide_claim()`. Create a set comprehension `duplicate_set = {(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}` that normalizes each earlier claim's vendor and pairs it with the date.

- [x] **Step 4:** Implement FIN-001 meal limit check. Look up `claim["grade"]` in `rules["meal_limit"]` dict. If the grade exists and `claim["amount"] <= limit`, the check passes. Store the check as a dict with rule_id="FIN-001", name="Meal expense within grade limit", checked=f"₹{amount} for grade {grade} (limit ₹{limit})" or appropriate message for missing grade, and passed=True/False.

- [x] **Step 5:** Implement FIN-003 deadline check. Parse `claim["expense_date"]` using `date.fromisoformat()`, calculate `age_days = (today - expense_date).days`, compare against `rules["max_age_days"]`. The check passes if `age_days <= max_age_days`. Store the check with rule_id="FIN-003", name="Submitted within deadline", checked=f"expense date {expense_date}, {age_days} days old (limit {max_age_days} days)", passed=True/False.

- [x] **Step 6:** Implement FIN-008 duplicate check. Normalize `claim["vendor"]` and check if `(_normalize_vendor(claim["vendor"]), claim["expense_date"])` is in `duplicate_set`. Store the check with rule_id="FIN-008", name="Not a duplicate", checked=f"vendor '{claim['vendor']}' on {claim['expense_date']}", passed=True if not in set.

- [x] **Step 7:** Determine the decision based on the three checks. If FIN-008 failed (duplicate), return decision="refused", decided_by="FIN-008". Else if FIN-003 failed (deadline), return decision="refused", decided_by="FIN-003". Else if all three passed, return decision="approved", decided_by="AUTO-001". Otherwise (FIN-001 failed or any other issue), return decision="manager_review", decided_by="".

- [x] **Step 8:** Construct and return the result dict: `{"decision": decision, "decided_by": decided_by, "checks": [check1, check2, check3]}` where the checks list contains all three checks in order (FIN-001, FIN-003, FIN-008).

- [x] **Step 9:** Remove the `raise NotImplementedError(...)` line.
