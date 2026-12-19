# Module 4: Execution Plan

## Files to Change

### 1. `claim_rules.py`
**What:** Fill in the `decide_claim()` function body (currently raises `NotImplementedError`)

**Why:** This is the only application code change required. The function signature and docstring are already complete; we implement the logic inside.

**Changes:**
- Remove the `raise NotImplementedError` line
- Add helper function to normalize vendor names
- Implement the three rule checks (FIN-001, FIN-003, FIN-008)
- Build the duplicate detection set from `earlier_claims`
- Return the decision dict with `decision`, `decided_by`, and `checks`

## Tests to Write

None. The locked test file `tests/test_module4.py` already has 11 tests covering all requirements:
- Meal limit at, under, and over the limit
- Different grades and unknown grades
- Deadline at 30 days and at 31 days
- Duplicate detection with vendor normalization
- Same vendor on different dates (not a duplicate)
- Decision precedence (duplicate wins over deadline)
- Check structure validation

If additional edge cases are discovered during implementation, any extra tests will go in a new file `tests/test_module4_extra.py`.

## Tests to Run

After implementation:
1. `uv run pytest tests/test_module4.py` - verify all 11 module tests pass
2. `uv run pytest` - verify all earlier module tests still pass
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` - verify receipt RC-14 is approved automatically
4. `uv run check.py` - verify all code quality checks pass

## What Will Not Be Done

- **No changes to given files:** `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, and `tests/test_module4.py` remain unchanged
- **No new features:** Only implement the three rules as specified; no additional validation, no new rule types
- **No database or file changes:** The function is pure and works only with its arguments
- **No AI calls:** All logic is deterministic Python code

## Order of Work

1. Write the helper function to normalize vendor names
2. Implement FIN-001 (meal limit check)
3. Implement FIN-003 (deadline check)
4. Implement FIN-008 (duplicate check with set lookup)
5. Implement the decision logic with correct precedence
6. Build the return dictionary with all three checks
7. Run all tests and verify they pass
8. Test the integration via `ask.py` with receipt RC-14
9. Run code quality checks with `check.py`
