# Requirements - Module 3a: Expense Claims Tool

## Goal

Add a tool `get_my_expense_claims` to the MCP server that returns an employee's own expense claims. This is FinnacleDesk's first tool for private data, so the security requirement is paramount: an employee must never see another employee's claims, regardless of how the AI model phrases the request.

## Functional Requirements

### FR1: Return only the asker's claims
The tool returns a JSON list of expense claims for the employee whose ID is in the request's `_meta.asker_id`. Each claim includes all 9 fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount` (as a whole number in rupees), `status`, `decided_by`, and `submitted_on` (both dates as YYYY-MM-DD strings).

**Test:** Call the tool as employee E017; it returns only claim EXP-0033. Call as E012; it returns only EXP-0031 and EXP-0027.

### FR2: Sort by submission date, newest first
Claims are sorted by `submitted_on` in descending order (most recent submission first).

**Test:** E012's claims come back as [EXP-0031, EXP-0027] because EXP-0031 was submitted on 2026-12-02 and EXP-0027 on 2026-11-21.

### FR3: Return empty list when no claims exist
If the employee has no claims in the CSV, or if the employee ID is unknown, return an empty JSON list `[]`, not an error.

**Test:** Call the tool as employee E999 (not in the data); it returns `[]`.

### FR4: No input parameters
The tool accepts no arguments at all. The employee ID comes from the system (the request's `_meta`), never from the AI model's arguments. A Pydantic model with no fields validates the empty input.

**Test:** The tool's input schema has no properties.

### FR5: Clear error when asker is missing
If the request's `_meta` has no `asker_id`, the tool raises an error with a message that includes the word "asker".

**Test:** Call the tool with no `_meta.asker_id`; the result is an error containing "asker".

## Guardrails

**G1: Employee isolation**
The tool reads the asker's ID from `ctx.request_context.meta.asker_id` using `getattr()` (because meta is an object, not a dictionary). The AI model never controls whose claims are returned. This design makes it impossible for the model to request another employee's data, even if prompted to do so.

**How enforced:** The tool's signature accepts no parameters other than `ctx: Context`. The Pydantic input model is empty. The filtering logic uses only `asker_id` from meta.

**G2: MCP protocol integrity**
The tool logs to standard error only. Nothing writes to standard output, which carries the MCP server's JSON protocol. A single print to stdout would break the connection.

**How enforced:** Use `logger.info()` and `logger.error()`, never `print()`. The existing `search_handbook` tool shows this pattern.

**G3: Fail securely**
If there is no asker in the meta, the tool refuses with an error rather than returning all claims or an empty list.

**How enforced:** Check `asker_id` at the start of the function. If it is `None`, raise `ValueError("No asker_id in request metadata")`.

## Out of Scope

- Filtering by date, status, or category (the agent will handle that by reading the JSON)
- Validating the employee exists in `employees.csv` (an unknown ID just gets an empty list)
- Aggregating or summarizing the claims (the model does that)
- Writing or updating claims

## Testing Plan

| Requirement | Test Command | Expected Result |
|-------------|--------------|-----------------|
| FR1, FR2 | `uv run pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims` | E017 gets [EXP-0033] |
| FR1, FR2 | `uv run pytest tests/test_module3a.py::test_claims_come_newest_first` | E012 gets [EXP-0031, EXP-0027] in that order |
| FR1 | `uv run pytest tests/test_module3a.py::test_each_claim_has_the_described_fields` | Claim has all 8 tested fields with correct values |
| FR3 | `uv run pytest tests/test_module3a.py::test_an_unknown_employee_gets_no_claims` | E999 gets `[]` |
| FR4 | `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` | Input schema has no properties |
| FR5 | `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` | Result is an error containing "asker" |
| All | `uv run tools_check.py --as E017` | Lists EXP-0033 only |
| All | `uv run tools_check.py --as E012` | Lists EXP-0031 and EXP-0027 only |
| Code quality | `uv run check.py` | Every line passes |

Word count: 298 words (requirements section).
