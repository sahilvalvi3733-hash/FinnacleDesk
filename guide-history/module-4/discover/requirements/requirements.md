# Module 4: Requirements

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether an employee's expense claim should be approved, refused, or sent to a manager, using three finance policy rules in plain Python code. The function is pure (no AI calls, file access, database queries, or system clock) so it can be tested reliably and cannot be fooled by text on a receipt.

## Functional Requirements

### FR-1: Meal limit check (FIN-001)
The function checks if the claim amount is within the meal limit for the employee's grade:
- Grade 1: ₹1,500 per meal
- Grade 2: ₹2,000 per meal
- Grade 3: ₹2,500 per meal
- An amount exactly equal to the limit passes; even ₹1 over fails
- If the grade is empty or not in the rules, the check fails

### FR-2: Deadline check (FIN-003)
The function checks if the expense is within the allowed age:
- Maximum age is 30 calendar days from today's business date
- An expense exactly 30 days old passes; 31 days old fails
- Dates are compared as `datetime.date` objects, never as strings
- Age is calculated as `(today - expense_date).days`

### FR-3: Duplicate check (FIN-008)
The function checks if the employee has already filed a claim with the same vendor and expense date:
- Build a set of `(normalized_vendor, expense_date)` pairs once from `earlier_claims` for O(1) lookup
- Normalize vendors by collapsing multiple spaces to one and converting to uppercase: `" ".join(vendor.split()).upper()`
- Example: "Cafe  Aroma " becomes "CAFE AROMA"
- The current claim's vendor is normalized the same way and checked against the set

### FR-4: Decision logic
Return one of three decisions with the appropriate `decided_by` value:
- **"refused"** if FIN-008 (duplicate) fails → `decided_by: "FIN-008"`
- **"refused"** if FIN-003 (deadline) fails and not a duplicate → `decided_by: "FIN-003"`
- **"manager_review"** if FIN-001 (meal limit) fails and not refused → `decided_by: ""`
- **"manager_review"** if the grade has no known limit → `decided_by: ""`
- **"approved"** only if all three rules pass → `decided_by: "AUTO-001"`

Precedence: FIN-008 > FIN-003 > anything else. All three checks are always evaluated and returned.

### FR-5: Check results
Each check result includes:
- `rule_id`: "FIN-001", "FIN-003", or "FIN-008"
- `name`: descriptive name of the rule
- `checked`: what was compared, in plain English with formatted rupees (e.g., "₹1,200 against the grade 3 limit of ₹2,500")
- `passed`: boolean

The function returns all three checks in the order: FIN-001, FIN-003, FIN-008.

## Guardrails

**G-1: Pure function**  
`decide_claim()` makes no external calls or side effects: no AI model calls, no file reads, no database queries, no system clock access. Everything it needs arrives as function arguments. This makes the decision logic testable and impossible to manipulate via prompt injection or malicious receipt text.

**G-2: Conservative approval**  
Anything not clearly fine goes to "manager_review", never to "approved". Examples: amount over the limit, grade not in the rules, any failed rule that isn't an outright refusal. Only claims that pass all three rules unambiguously are approved.

**G-3: Immutable tests**  
The file `tests/test_module4.py` is locked and cannot be changed. Any additional tests must go in a new file. This ensures the requirements are tested exactly as specified.

**G-4: Minimal scope**  
Only `claim_rules.py` changes. The given files (`claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, and the tests) remain unchanged.

## How Each Requirement Will Be Tested

**FR-1 (Meal limit):**
- Test a claim at exactly the limit (passes)
- Test a claim ₹1 over the limit (manager review)
- Test limits for different grades (grade 1 at ₹1,800 fails, grade 2 at ₹1,800 passes)
- Test an empty grade (manager review)

**FR-2 (Deadline):**
- Test a claim exactly 30 days old (passes)
- Test a claim 31 days old (refused with FIN-003)

**FR-3 (Duplicate):**
- Test a claim with the same normalized vendor and date as an earlier claim (refused with FIN-008)
- Test that "Cafe  Aroma " (extra spaces) matches "CAFE AROMA" (uppercase)
- Test that the same vendor on a different date is not a duplicate

**FR-4 (Decision logic):**
- Test that a duplicate is refused with decided_by "FIN-008" even when it's also past the deadline
- Test that a claim passing all rules is approved with decided_by "AUTO-001"

**FR-5 (Check results):**
- Verify all checks have `rule_id`, `name`, `checked`, and `passed` fields
- Verify the `checked` field contains meaningful comparison text

**Integration tests:**
- Run `uv run pytest tests/test_module4.py` (all pass)
- Run `uv run pytest` (all earlier tests still pass)
- File RC-14 via `ask.py` and confirm it's approved automatically
- Run `uv run check.py` (all lines pass)
