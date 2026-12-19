# Code generation plan: Module 3a

This plan lists the steps to add the `get_my_expense_claims` tool to `finnacle_mcp_server/server.py`. Each checkbox will be ticked when that step is complete.

## Steps

- [x] **Step 1:** Define an empty Pydantic input model `GetMyExpenseClaimsInput(BaseModel)` with no fields, to validate that the tool accepts no arguments.

- [x] **Step 2:** Define the tool function `get_my_expense_claims(ctx: Context) -> str` with the `@mcp.tool()` decorator. The function signature has only the `ctx` parameter, no other inputs.

- [x] **Step 3:** Write the tool's docstring describing what it returns (a JSON list of the employee's expense claims, newest first by expense_date), the nine fields in each claim (claim_id, employee_id, expense_date as YYYY-MM-DD, vendor, category, amount as integer in rupees, status, decided_by, submitted_on as YYYY-MM-DD), and that it takes no input.

- [x] **Step 4:** Inside the tool function, call `asker_id = asker_id_from(ctx)` to read who is asking from the request metadata. If `asker_id` is `None`, raise a `ValueError` with the message `"No asker_id in request metadata"` (contains the word "asker").

- [x] **Step 5:** Log the call at INFO level using `logger.info("get_my_expense_claims called by %s", asker_id)`.

- [x] **Step 6:** Open `data/expense_claims.csv` using Python's `csv.DictReader` in a `with` block. Use `Path(__file__).parent.parent / "data" / "expense_claims.csv"` to get the file path relative to the server module.

- [x] **Step 7:** Read all rows from the CSV and filter to include only rows where `row["employee_id"] == asker_id`. Store the filtered claims in a list.

- [x] **Step 8:** Sort the filtered claims by `expense_date` in descending order (newest first) using `sorted(claims, key=lambda c: c["expense_date"], reverse=True)`.

- [x] **Step 9:** Convert each claim dictionary to have `amount` as an integer (cast from the CSV's string value using `int(row["amount"])`). Keep all other fields as strings from the CSV.

- [x] **Step 10:** Return the claims as JSON using `json.dumps(claims, ensure_ascii=False)`, following the pattern of `search_handbook`.

- [x] **Step 11:** Add the import `from pathlib import Path` at the top of the file, after the existing imports.

- [x] **Step 12:** Verify no code prints to standard output (only `logger` calls to stderr, and the final `json.dumps()` return value which the MCP framework handles).
