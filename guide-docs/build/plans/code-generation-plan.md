# Code Generation Plan - Module 3a

## Steps

- [x] **Step 1:** Read the current `finnacle_mcp_server/server.py` to understand the exact location and existing patterns.

- [x] **Step 2:** Define the Pydantic input model `GetMyExpenseClaimsInput` as an empty class (no fields) that inherits from `BaseModel`. This enforces that the tool accepts no arguments.

- [x] **Step 3:** Write the `@mcp.tool()` decorator and function signature for `get_my_expense_claims` with only `ctx: Context` as a parameter.

- [x] **Step 4:** Write the docstring for the AI model, describing:
  - What the tool returns (a JSON list of the employee's expense claims)
  - That it takes no input
  - Each field in the returned claims and its format (dates as YYYY-MM-DD, amounts as rupees)

- [x] **Step 5:** Implement the asker check: use `getattr(ctx.request_context.meta, "asker_id", None)` to read who is asking. If `None`, raise `ValueError("No asker_id in request metadata")`.

- [x] **Step 6:** Add logging with `logger.info()` to log the call and the asker (to standard error only).

- [x] **Step 7:** Read and parse `data/expense_claims.csv` using Python's `csv` module (using `csv.DictReader` to get each row as a dictionary).

- [x] **Step 8:** Filter the claims: keep only rows where `employee_id` equals `asker_id`.

- [x] **Step 9:** Convert the `amount` field from string to integer for each claim.

- [x] **Step 10:** Sort the filtered claims by `submitted_on` in descending order (newest first).

- [x] **Step 11:** Return the claims as a JSON string using `json.dumps()` with `ensure_ascii=False`.

- [x] **Step 12:** Run `uv run pytest tests/test_module3a.py` to verify all 6 tests pass.

- [x] **Step 13:** Run `uv run tools_check.py --as E017` and verify it lists only EXP-0033.

- [x] **Step 14:** Run `uv run tools_check.py --as E012` and verify it lists only EXP-0031 and EXP-0027.

- [x] **Step 15:** Run `uv run check.py` and verify every line passes.

- [x] **Step 16:** Write the test report with real output from all test runs.
