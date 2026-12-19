# Module 4: Code Generation Plan

## File: `claim_rules.py`

### Step 1: Create helper function to normalize vendor names
- [x] Add `_normalize_vendor(vendor: str) -> str` function above `decide_claim()`
- [x] Implementation: `return " ".join(vendor.split()).upper()`
- [x] This collapses multiple spaces to one and converts to uppercase
- [x] Example: "Cafe  Aroma " becomes "CAFE AROMA"

### Step 2: Build the duplicate detection set
- [x] At the start of `decide_claim()`, create empty set: `earlier_set = set()`
- [x] Loop through `earlier_claims` and add `(_normalize_vendor(c["vendor"]), date.fromisoformat(c["expense_date"]))` to the set
- [x] This converts vendor to normalized form and date string to `date` object
- [x] The set enables O(1) duplicate lookup

### Step 3: Parse the current claim's expense date
- [x] Parse `claim["expense_date"]` to a `date` object: `expense_date = date.fromisoformat(claim["expense_date"])`
- [x] This converts the YYYY-MM-DD string to a date we can do arithmetic on

### Step 4: Implement FIN-001 meal limit check
- [x] Get the grade: `grade = claim["grade"]`
- [x] Look up the limit: `limit = rules["meal_limit"].get(grade)`
- [x] Check if limit exists and amount is within it: `passed = limit is not None and claim["amount"] <= limit`
- [x] Format the amount for display: use f-string with `:,.0f` for whole rupees
- [x] Build the check dict with `rule_id: "FIN-001"`, descriptive `name`, `checked` message showing amount vs limit for the grade, and `passed` boolean
- [x] Example `checked`: "₹1,200 against the grade 3 limit of ₹2,500"

### Step 5: Implement FIN-003 deadline check
- [x] Calculate age in days: `age_days = (today - expense_date).days`
- [x] Check if within limit: `passed = age_days <= rules["max_age_days"]`
- [x] Build the check dict with `rule_id: "FIN-003"`, descriptive `name`, `checked` message showing the age and the limit, and `passed` boolean
- [x] Example `checked`: "expense is 2 days old (limit: 30 days)"

### Step 6: Implement FIN-008 duplicate check
- [x] Normalize the current claim's vendor: `norm_vendor = _normalize_vendor(claim["vendor"])`
- [x] Check if the pair exists in the set: `passed = (norm_vendor, expense_date) not in earlier_set`
- [x] Build the check dict with `rule_id: "FIN-008"`, descriptive `name`, `checked` message showing the vendor and date being checked, and `passed` boolean
- [x] Example `checked`: "CAFE AROMA on 2026-12-07 (checking for duplicate)"

### Step 7: Store all three checks in a list
- [x] Create list: `checks = [check_fin001, check_fin003, check_fin008]`
- [x] The order is important: FIN-001, FIN-003, FIN-008

### Step 8: Determine the decision and decided_by
- [x] Check in precedence order:
  - [x] If FIN-008 failed (duplicate): `decision = "refused"`, `decided_by = "FIN-008"`
  - [x] Else if FIN-003 failed (deadline): `decision = "refused"`, `decided_by = "FIN-003"`
  - [x] Else if FIN-001 failed (meal limit or unknown grade): `decision = "manager_review"`, `decided_by = ""`
  - [x] Else all three passed: `decision = "approved"`, `decided_by = "AUTO-001"`

### Step 9: Return the result dictionary
- [x] Return: `{"decision": decision, "decided_by": decided_by, "checks": checks}`
- [x] This matches the structure expected by `claim_decision.py` and the tests

### Step 10: Remove the NotImplementedError line
- [x] Delete the line: `raise NotImplementedError("Module 4: fill in decide_claim()")`
