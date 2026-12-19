# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool function.

**Where:** After the existing `search_handbook` tool, below the comment "Module 3a: add the get_my_expense_claims tool below this line."

**What it does:**
- Declares an empty Pydantic input model `GetMyExpenseClaimsInput` with no fields
- Defines the `@mcp.tool()` function `get_my_expense_claims` with:
  - No parameters except `ctx: Context`
  - A docstring describing what it returns for the AI model
  - Logic that:
    1. Reads `asker_id` from `ctx.request_context.meta` using `getattr()`
    2. Raises `ValueError` if `asker_id` is `None`
    3. Reads and parses `data/expense_claims.csv`
    4. Filters claims where `employee_id` matches `asker_id`
    5. Sorts by `submitted_on` descending (newest first)
    6. Returns the claims as a JSON string
- Logs the call to standard error

## Tests to Run

After implementation:
1. `uv run pytest tests/test_module3a.py` - all 6 tests must pass
2. `uv run tools_check.py --as E017` - should list only EXP-0033
3. `uv run tools_check.py --as E012` - should list only EXP-0031 and EXP-0027
4. `uv run check.py` - all checks must pass

## What Will Not Be Done

- No changes to `mcp_runtime.py`, `handler.py`, or any other files (they already work)
- No changes to the locked test file `tests/test_module3a.py`
- No new data files or configuration
- No agent logic to decide when to call this tool (that's part 3b)
- No CSV validation or error handling beyond checking for the asker (the CSV structure is stable)
- No caching of CSV data (the file is small and reads are fast)

## Work Units

This module has one unit of work:
1. Add the `get_my_expense_claims` tool to `finnacle_mcp_server/server.py`
