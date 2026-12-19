# Requirements Verification Questions: Module 4

## Question 1: Meal limit check when grade is unknown
When an employee's grade is empty or not found in the rule card's meal limits, should decide_claim():

A. Approve the claim if the amount is zero or very small (under ₹100)  
B. Send to manager_review regardless of amount **(Recommended)**  
C. Use the lowest grade's limit (Grade 1, ₹1500) as a default  
D. Refuse the claim with FIN-001  
E. Other (please describe)

**Why B:** The module's rules say "anything not clearly fine goes to manager_review, never to approval". An unknown grade means we can't verify the limit, so a person should decide.

[Answer]: B

---

## Question 2: Date comparison with expense_date as text
The claim's expense_date arrives as a string "YYYY-MM-DD". Should the date comparison:

A. Parse expense_date to datetime.date, then compare **(Recommended)**  
B. Compare the strings directly (they sort correctly as YYYY-MM-DD)  
C. Parse both to datetime objects with time 00:00:00  
D. Other (please describe)

**Why A:** The module's rules say "compare dates as dates (datetime.date), never as text". Parsing to date objects makes the intent clear and prevents mistakes if the format ever changes.

[Answer]:A

---

## Question 3: Vendor normalization for duplicate detection
To compare vendors "without regard to capitals or extra spaces", should the normalization:

A. Convert to lowercase and strip leading/trailing spaces only  
B. Convert to lowercase, strip spaces, and collapse multiple spaces inside to one **(Recommended)**  
C. Remove all spaces entirely  
D. Use casefold() for international text instead of lower()  
E. Other (please describe)

**Why B:** "Cafe  Aroma " (with extra spaces) should match "CAFE AROMA". Lowercasing handles capitals, strip() removes edges, and collapsing runs of spaces handles extras inside. This matches the test case.

[Answer]:Other- Change both names to capitals and remove extra spaces before comparing them. Build a set of (vendor, date) pairs once from the earlier claims, and look each new claim up in it.

---

## Question 4: Order of refusal when multiple rules fail
If a claim is both a duplicate (FIN-008) and past the deadline (FIN-003), which decided_by should be returned?

A. FIN-008 (duplicate wins) **(Recommended)**  
B. FIN-003 (deadline wins)  
C. The first rule that failed  
D. Other (please describe)

**Why A:** The test `test_a_duplicate_wins_over_the_deadline` expects decided_by == "FIN-008". The docstring says duplicate is refused first, then deadline.

[Answer]:A

---

## Question 5: What "30 days old passes" means exactly
If today is 2026-12-09 and the expense_date is 2026-11-09, that's exactly 30 days. Should this:

A. Pass (30 days is within the limit) **(Recommended)**  
B. Fail (only 0-29 days pass)  
C. Other (please describe)

**Why A:** The docstring says "at most max_age_days old passes (30 days passes, 31 fails)". The test `test_thirty_days_old_passes` with expense_date 2026-11-09 and today 2026-12-09 expects "approved".

[Answer]:A

---

## Question 6: Structure of the checks list
Each check in the returned checks list should include:

A. Only rule_id and passed  
B. rule_id, name, checked (a string describing what was compared), passed **(Recommended)**  
C. rule_id, name, checked, passed, and expected_value  
D. Other (please describe)

**Why B:** The docstring says 'Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}'. The test `test_each_check_says_what_was_compared` expects check["checked"] to exist and be non-empty.

[Answer]:B

---

## Assumptions

1. **The three rules are checked in order:** FIN-001 (meal limit), FIN-003 (deadline), FIN-008 (duplicate), and all three checks are always returned in the checks list, even if one fails.

2. **Earlier claims include all statuses:** The earlier_claims list includes claims with any status (approved, refused, manager_review), not just approved ones. This matches how claims_store.get_claims_for() returns all claims for the employee.

3. **Amount is always a valid number:** The claim["amount"] has already been validated as a number (float or int) by the time it reaches decide_claim().

4. **Vendor strings are already trimmed:** We'll apply the normalization (lowercase, collapse spaces) during comparison, but we won't modify the original claim["vendor"] in the check's "checked" field.

5. **Date parsing won't fail:** The expense_date string is always in valid "YYYY-MM-DD" format, so datetime.date.fromisoformat() won't raise an exception.
