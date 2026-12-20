# Module 4: Requirements Verification Questions

Please answer each question below. Mark your chosen option and fill in [Answer] with your decision.

---

## Question 1: Duplicate detection vendor normalization

When comparing vendors to detect duplicates (FIN-008), how should we normalize the vendor names?

**A.** Strip all spaces and convert to uppercase: "Cafe  Aroma " becomes "CAFEAROMA"  
**B.** Replace multiple spaces with one space and convert to uppercase: "Cafe  Aroma " becomes "CAFE AROMA"  
**C.** Only strip leading/trailing spaces and convert to uppercase: "Cafe  Aroma " becomes "CAFE  AROMA"  
**D.** Other (please describe)

**Recommended: B** – This handles extra spaces between words while keeping words separate, matching the docstring's example ("Cafe  Aroma" matches "CAFE AROMA").

[Answer]: B — Normalize vendor names with " ".join(vendor.split()).upper() ("Cafe  Aroma " -> "CAFE AROMA"), and build a set of (normalized_vendor, expense_date_as_date) pairs once from earlier_claims so duplicate lookup is O(1).

---

## Question 2: Check order and early exits

If a claim fails multiple rules, should we:

**A.** Check all three rules and return the first failed rule by priority (FIN-008 > FIN-003 > FIN-001)  
**B.** Check in order and exit immediately when a rule fails (stop at duplicate, then deadline, then meal limit)  
**C.** Check all rules always and report all failures  
**D.** Other (please describe)

**Recommended: A** – The tests show that FIN-008 (duplicate) wins over FIN-003 (deadline) even when both fail. We should check all rules but return the highest-priority refusal.

[Answer]: A — Always evaluate and return all 3 checks in order: FIN-001, FIN-003, FIN-008. Precedence for the decision: if FIN-008 fails -> "refused" (decided_by "FIN-008"); else if FIN-003 fails -> "refused" (decided_by "FIN-003"); else if FIN-001 fails -> "manager_review" (decided_by ""); only if all 3 pass -> "approved" (decided_by "AUTO-001"). Keep decide_claim() completely pure (no AI call, files, DB, or clock).

---

## Question 3: Date comparison for deadline

The deadline rule (FIN-003) says "30 days passes, 31 fails". With today = 2026-12-09:

**A.** An expense on 2026-11-09 (exactly 30 days ago) passes  
**B.** An expense on 2026-11-10 (29 days ago) passes, but 2026-11-09 (30 days) fails  
**C.** Calculate using timedelta and check if days <= 30  
**D.** Other (please describe)

**Recommended: A** – The docstring and test confirm that 30 days passes. We calculate `(today - expense_date).days` and check if `<= max_age_days`.

[Answer]: A — Parse dates with datetime.date.fromisoformat() and compare as date objects: age = (today - expense_date).days <= rules["max_age_days"] (30 days passes; 31 days fails and is refused under FIN-003).

---

## Question 4: Empty or unknown grade handling

When the employee's grade is an empty string or not in the meal_limit dictionary:

**A.** Return "refused" with decided_by "FIN-001"  
**B.** Return "manager_review" with decided_by ""  
**C.** Treat it as passing FIN-001 (no limit to check)  
**D.** Other (please describe)

**Recommended: B** – The docstring says "anything not clearly fine goes to manager_review... for example... no limit known for the grade". The test confirms this.

[Answer]: B — An unknown/empty grade (not in rules["meal_limit"]) fails FIN-001 and goes to "manager_review" with decided_by "" (never "approved"). Also, an amount exactly equal to the limit (amount <= limit) passes; even ₹1 over goes to "manager_review".

---

## Question 5: "checked" field content

For the "checked" field in each check result, what level of detail should we provide?

**A.** Just the values: "2600 against 2500"  
**B.** The values with labels: "amount ₹2600 against limit ₹2500 for grade 3"  
**C.** A simple comparison statement: "₹2,600 (grade 3 limit: ₹2,500)"  
**D.** Other (please describe)

**Recommended: B** – Clear labels help anyone reading the check understand what was compared. Use rupee symbols and include relevant context like grade or days.

[Answer]: B — Describe what was compared in plain words with whole rupees formatted with commas, e.g., "₹1,200 against the grade 3 limit of ₹2,500".

---

## Question 6: Earlier claims structure assumption

The `earlier_claims` list contains dictionaries with at least "vendor" and "expense_date" keys. Should we:

**A.** Assume the data is clean and directly use the values  
**B.** Add defensive checks for missing keys or None values  
**C.** Normalize vendor strings even if already normalized in the database  
**D.** Other (please describe)

**Recommended: C** – Always normalize when building the duplicate set. Don't assume earlier_claims has already normalized vendors. The function signature says they have vendor and expense_date, so we can assume those keys exist.

[Answer]: C — Always normalize vendor names (uppercase, collapsed spaces) and parse dates as datetime.date when building the set once from earlier_claims.

---

## Assumptions

Based on the code I've read, I'm making these assumptions:

1. **Date format**: The `expense_date` field in both `claim` and `earlier_claims` is a string in "YYYY-MM-DD" format that can be parsed with `datetime.date.fromisoformat()`.

2. **Amount is numeric**: The `amount` field is already a number (int or float), not a string.

3. **Grade is a string**: The `grade` field is a string like "1", "2", "3", or "" (empty for unknown).

4. **Rules dict structure**: The `rules` dict has exactly the structure shown in the test: `{"meal_limit": {grade: limit}, "max_age_days": int}`.

5. **Return structure**: Every check must have `rule_id`, `name`, `checked`, and `passed`. The result must have `decision`, `decided_by`, and `checks`.

6. **Decision priority**: "refused" takes precedence over everything. If not refused, we return "approved" only if all pass; otherwise "manager_review".

Please confirm these assumptions are correct or note any corrections.

---

Please fill in your answers above and let me know if you'd like to discuss any of these questions.
