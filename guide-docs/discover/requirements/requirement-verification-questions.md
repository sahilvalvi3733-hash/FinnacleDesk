# Requirement verification questions: Module 3a

These questions clarify design decisions where the answer changes what I build. I've marked my recommended option with **(recommended)** and explained why in one sentence.

---

## Question 1: How should the tool handle CSV parsing errors?

If `expense_claims.csv` is missing or corrupted (bad row, wrong columns), what should the tool do?

A) Raise an error that stops the tool call  
B) Log the error to stderr and return an empty list  
C) Return a partial list of claims that could be parsed  
D) Other (please describe)

**(recommended)** **A** — The desk depends on accurate claim data, so a silent failure or partial data could mislead the employee.

[Answer]: A — Raise an error on missing/corrupted CSV. Read data/expense_claims.csv fresh on every call (never cache in memory). Also note Assumption 3 is wrong: sort newest first by expense_date descending (NOT submitted_on).

---

## Question 2: What date format should submitted_on use?

The CSV has `submitted_on` as a date. Should it be returned in the same YYYY-MM-DD format as `expense_date`?

A) Yes, same format: YYYY-MM-DD  
B) Include time if available (the CSV has only dates, so this would be YYYY-MM-DD 00:00:00 or similar)  
C) Return as-is from the CSV, whatever format that is  
D) Other (please describe)

**(recommended)** **A** — Consistent date format makes the AI model's job simpler, and the CSV has only dates, no times.

[Answer]: A — Return both expense_date and submitted_on as YYYY-MM-DD strings as in the CSV.

---

## Question 3: Should decided_by be included in the tool's output?

The CSV has a `decided_by` column (the approver or AUTO-001 for automatic approval). Should the tool return this field?

A) Yes, include it — an employee might ask "who approved my meal claim?"  
B) No, leave it out — it's not in the success criteria, so it's scope creep  
C) Include it only for approved or rejected claims (not pending)  
D) Other (please describe)

**(recommended)** **A** — It's one field, already in the data, and answers a natural question. Leaving it out means the agent can't answer that question later.

[Answer]: A — Include every column of data/expense_claims.csv (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on), keeping empty decided_by for pending claims as "" (do not omit it).

---

## Question 4: Should amount have a currency symbol or units?

The task says "amounts in rupees". Should the tool return:

A) A plain number, for example `4200`  
B) A string with the symbol, for example `"₹4200"`  
C) A string with the word, for example `"4200 rupees"`  
D) Other (please describe)

**(recommended)** **A** — The description says "amounts in rupees", so the unit is known. A number lets the AI model do math (sum claims, check limits) without parsing text.

[Answer]: A — Plain whole integer (e.g. 4200, with no ₹ sign).

---

## Question 5: What if expense_claims.csv exists but employees.csv is missing?

The tool filters claims by employee ID from the asker. Does it need to check that the employee exists in `employees.csv`?

A) Yes, check employees.csv exists and has the asker's ID; fail if not  
B) No, just filter the claims by employee_id — if no claims match, return an empty list  
C) Check employees.csv only to validate the employee exists, but don't load any other fields from it  
D) Other (please describe)

**(recommended)** **B** — The test `test_an_unknown_employee_gets_no_claims` expects an empty list, not an error, so checking `employees.csv` is not needed.

[Answer]: B — Filter claims by asker_id and return an empty JSON list [] if none match (do not validate against employees.csv). The tool takes NO inputs from the model at all (validate empty input with a Pydantic BaseModel with no fields), and reads who is asking from _meta via getattr(ctx.request_context.meta, "asker_id", None) / asker_id_from(ctx). If no asker is present, raise an error containing the word "asker" (e.g. "No asker_id in request metadata").

---

## Question 6: Should the tool log every call, or only errors?

The existing `search_handbook` logs every call with the asker's ID. Should `get_my_expense_claims` do the same?

A) Yes, log every call with the asker's ID at INFO level  
B) Log only errors (missing asker, file not found, parse failure)  
C) Log nothing; the desk already traces tool calls  
D) Other (please describe)

**(recommended)** **A** — Consistent with the existing tool, and INFO logs are useful for understanding usage patterns in a finance system (audit trail).

[Answer]: A — Log every call at INFO level to stderr only via logger (never print() to stdout, which breaks MCP).

---

## Assumptions I am making

1. The CSV file path is relative to the project folder, so `data/expense_claims.csv` will be found by the server process (which runs with `cwd=PROJECT_FOLDER`).
2. The CSV has the exact columns the test expects: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `submitted_on`.
3. "Newest first" means sorted by `submitted_on` descending (the date the claim was filed, not the date of the expense itself).
4. The tool's description in the docstring should match the detail level of `search_handbook`: what it returns, the format of each field, and that it takes no input.

If any of these assumptions are wrong, please let me know.
