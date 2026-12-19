# Requirement Verification Questions - Module 3a

## Question 1: Date field format in CSV vs output

The CSV file has dates like "2026-12-07". Should the tool return them in the same format (YYYY-MM-DD as strings), or should it parse them and return them as date objects that the AI model might receive differently?

**Options:**
- A. Return dates as strings in YYYY-MM-DD format, exactly as they appear in the CSV
- B. Parse dates and return them as ISO format with time information
- C. Other (please describe)

**Recommended:** A. The success criteria describe dates as "YYYY-MM-DD", which matches the CSV format. This is simpler and matches what the model's description will promise.

[Answer]:A

## Question 2: Empty result when employee has no claims

When an employee exists in employees.csv but has no claims in expense_claims.csv (or when the employee ID is unknown), what should the tool return?

**Options:**
- A. An empty list `[]`
- B. An error message
- C. A message stating "No claims found"
- D. Other (please describe)

**Recommended:** A. The test `test_an_unknown_employee_gets_no_claims` expects `claims_for("E999") == []`, so an empty list is correct.

[Answer]:A

## Question 3: Amount field handling

The CSV shows amounts like "650" and "4200". Should these be returned as:

**Options:**
- A. Numbers (integers or floats)
- B. Strings (exactly as in CSV)
- C. Formatted currency strings with rupee symbol
- D. Other (please describe)

**Recommended:** A. Numbers are easier for the AI model to reason about (comparing, summing). The description will state they are in rupees.

[Answer]: Other - As whole numbers, as they are in the file, with no ₹ sign.

## Question 4: All fields from CSV

Should the tool return all 9 fields from the CSV (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on)?

**Options:**
- A. Yes, return all fields
- B. No, omit decided_by or other internal fields
- C. No, only return fields mentioned in the test
- D. Other (please describe)

**Recommended:** A. The test checks 8 fields explicitly but doesn't forbid others. Having all fields helps the model answer questions like "Who approved this?" Return all; the model can ignore what it doesn't need.

[Answer]:A

## Question 5: Error message wording

When there is no asker in the request meta, what should the error message say?

**Options:**
- A. "No asker_id in request metadata"
- B. "Missing asker information"
- C. "This tool requires an authenticated user"
- D. Other (please describe)

**Recommended:** B. Plain, clear English that the test checks for ("asker" should be in the message).

[Answer]:A

## Question 6: Reading the CSV file

Where should the tool read the expense_claims.csv file from?

**Options:**
- A. Hardcode the path as `data/expense_claims.csv` relative to the project root
- B. Use an environment variable
- C. Pass it as a configuration parameter
- D. Other (please describe)

**Recommended:** A. The existing `handbook_search.search` function likely reads from a fixed path. Keep it simple; this is a learning project running on one laptop.

[Answer]:A

---

## Assumptions

1. **CSV file location**: The tool will read `data/expense_claims.csv` relative to the project root (where `server.py`'s working directory is set by `mcp_runtime.py`).

2. **CSV structure is stable**: The CSV has the exact columns shown in the sample, in that order, with headers.

3. **Employee IDs are unique**: Each employee_id in the CSV is unique per row; there are no duplicate claim_ids.

4. **Sorting by date**: "Newest first" means sorting by `submitted_on` descending (the date the claim was submitted), not by `expense_date` (the date the expense occurred). The test data suggests this: EXP-0031 submitted on 2026-12-02 comes before EXP-0027 submitted on 2026-11-21.

5. **No data validation beyond asker check**: The tool doesn't validate whether the employee exists in employees.csv; it just filters claims by employee_id.

6. **MCP library version**: `mcp` 1.30.0 is correct (checked against the pinned version in pyproject.toml).
