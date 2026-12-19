# Execution plan: Module 3a

## Files to change

1. **`finnacle_mcp_server/server.py`** — Add the `get_my_expense_claims` tool after the comment "Module 3a: add the get_my_expense_claims tool below this line."

No other files change. The locked test file `tests/test_module3a.py` and the given files (`mcp_runtime.py`, `data/expense_claims.csv`, `data/employees.csv`) stay as they are.

## What the tool will do

The `get_my_expense_claims` tool will:

1. Define an empty Pydantic input model (a `BaseModel` with no fields) to validate that the tool accepts no arguments from the AI model.

2. Use the `@mcp.tool()` decorator, with a detailed docstring that describes what the tool returns (a JSON list of expense claims), the format of each field (dates as YYYY-MM-DD, amounts as integers in rupees), and that the tool takes no input.

3. Read who is asking from `ctx.request_context.meta.asker_id` using the existing helper function `asker_id_from(ctx)`. If no asker is present, raise a ValueError with a message containing the word "asker".

4. Open and parse `data/expense_claims.csv` fresh on every call using Python's `csv.DictReader`.

5. Filter the claims to include only rows where `employee_id` matches the asker's ID.

6. Sort the filtered claims by `expense_date` in descending order (newest expense first).

7. Convert each claim to a dictionary with all nine CSV columns: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount` (as an integer), `status`, `decided_by`, `submitted_on`.

8. Return the list as JSON using `json.dumps()`, following the pattern of `search_handbook`.

9. Log the call at INFO level to stderr, including the asker's ID, using the existing `logger`.

## Tests that will verify the work

All tests are already written in `tests/test_module3a.py`:

- `test_the_tool_exists` — confirms the MCP server lists a tool called `get_my_expense_claims`.
- `test_an_employee_sees_only_their_own_claims` — verifies E017 sees only claim EXP-0033.
- `test_claims_come_newest_first` — verifies E012's two claims are sorted by expense_date descending.
- `test_each_claim_has_the_described_fields` — checks all eight named fields exist and dates are in YYYY-MM-DD format.
- `test_the_tool_takes_no_inputs` — verifies the input schema has no properties.
- `test_a_call_with_no_asker_is_refused` — verifies a call without `asker_id` in _meta returns an error mentioning "asker".
- `test_an_unknown_employee_gets_no_claims` — verifies E999 gets an empty list.

Additional verification:

- `uv run tools_check.py --as E017` — should list EXP-0033 and no other employee's claim.
- `uv run tools_check.py --as E012` — should list only E012's claims (EXP-0031 and EXP-0027).
- `uv run check.py` — should pass every line.

## What I will not do

- I will not change `mcp_runtime.py`, the test file, or the data files.
- I will not cache claims in memory or read the CSV at module load time.
- I will not validate that the asker exists in `employees.csv`.
- I will not add an `employee_id` or any other input parameter to the tool.
- I will not add filtering, pagination, or date range parameters (the tool returns all of an employee's claims, sorted).
- I will not build the agent that decides when to call this tool (that's part 3b, later).
