# Requirements: Module 3a — get_my_expense_claims tool

## Goal

Add an MCP tool called `get_my_expense_claims` to the FinnacleDesk server. The tool returns an employee's own expense claims as JSON, sorted newest first by expense date. This is the desk's first tool for private data, so the security requirement is critical: an employee must never see another employee's claims, no matter how the question is phrased.

## Functional requirements

1. **The tool returns claims for the asker only.** It reads who is asking from `ctx.request_context.meta.asker_id` (set by the desk, never by the AI model). If no asker is present in the metadata, the tool raises an error containing the word "asker".

2. **The tool takes no inputs.** A Pydantic model with no fields validates the (empty) input, so the AI model has no way to name an employee or filter claims.

3. **Claims are sorted newest first by `expense_date` descending.** For example, a claim with expense_date `2026-12-07` appears before one with expense_date `2026-11-28`.

4. **The tool returns all nine columns from `data/expense_claims.csv`:** `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates are YYYY-MM-DD strings. Amount is a plain integer (rupees, no currency symbol). The `decided_by` field is an empty string `""` for pending claims.

5. **The tool reads `data/expense_claims.csv` fresh on every call.** It does not cache claims in memory.

6. **If the CSV is missing or corrupted, the tool raises an error** that stops the call. Silent failure or partial data could mislead the employee.

7. **The tool logs every call at INFO level to standard error,** including the asker's ID, following the pattern of `search_handbook`. Nothing is printed to standard output, which would break the MCP protocol.

8. **If the asker has no claims, the tool returns an empty JSON list `[]`.** It does not validate that the asker exists in `employees.csv`.

## Guardrails (what must never happen)

**An employee must never see another employee's claims.** The code enforces this in two ways:

1. The tool accepts no inputs from the AI model. The model writes a tool's arguments, so giving it no input parameters means it cannot name an employee or specify filters.

2. Who is asking comes from `ctx.request_context.meta.asker_id`, set by the desk before the model runs. The model never sees or controls this value. The tool filters claims to match only `employee_id == asker_id`.

If either of these is broken (for example, the tool adds an `employee_id` parameter, or reads the asker from the tool's arguments instead of from `_meta`), the guardrail fails.

## How each requirement will be tested

1. **Claims for asker only:** `test_an_employee_sees_only_their_own_claims` calls the tool as E017 and checks that only claim EXP-0033 (which belongs to E017) is returned.

2. **No inputs:** `test_the_tool_takes_no_inputs` reads the tool's input schema from the MCP server and checks that `properties` is empty.

3. **Sorted newest first:** `test_claims_come_newest_first` calls the tool as E012 (who has two claims) and checks that EXP-0031 (expense_date 2026-12-02) appears before EXP-0027 (expense_date 2026-11-20).

4. **All nine fields in correct format:** `test_each_claim_has_the_described_fields` checks that one claim has all eight named fields, and that `expense_date` is in YYYY-MM-DD format (for example `"2026-12-07"`).

5. **Fresh read on every call:** Not explicitly tested (would require modifying the CSV between calls), but the code will show that the CSV is opened and parsed inside the tool function, not at module load.

6. **CSV error handling:** Not tested in the locked test file, but the code will raise an error if the file is missing or cannot be parsed.

7. **Logging to stderr only:** Checked by running `uv run tools_check.py --as E017` and observing that the tool works (no broken pipe or protocol error from stdout pollution).

8. **Empty list for unknown employee:** `test_an_unknown_employee_gets_no_claims` calls the tool as E999 and checks that an empty list is returned.

9. **No asker in _meta:** `test_a_call_with_no_asker_is_refused` calls the tool without passing `asker_id` in the metadata and checks that `result.isError` is true and the error message contains "asker".

All tests run with `uv run pytest tests/test_module3a.py`. The tool is also checked with `uv run tools_check.py --as E017` and `--as E012` to see the JSON output for real employees.
