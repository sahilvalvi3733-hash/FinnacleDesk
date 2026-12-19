# Requirements Verification Questions - Module 2

## Question 1: Rule text boundaries
When parsing rules, should a rule's text include everything from its heading to the next heading (including blockquotes and nested lists)?

**Options:**
- A. Yes, include all content types (blockquotes, lists, paragraphs) until the next heading
- B. Only include direct paragraphs, skip blockquoted lists
- C. Strip all formatting and keep plain text only
- D. Other (please describe)

**Recommended:** A - The handbook uses blockquotes for lists (like the grade limits in FIN-001), and those are essential content.

[Answer]: A — Slice each rule's text from the end of its RULE_ID_PATTERN heading to the start of the next rule heading (or end of handbook), trimmed. Return dicts in handbook order with rule_id, title, text, and full_content = f"{rule_id} {title}\n\n{text}", skipping any section without a valid RULE_ID_PATTERN heading.

---

## Question 2: Score calculation edge cases
If Chroma returns a negative distance or a distance greater than 1 (edge cases), how should we handle the score?

**Options:**
- A. Clamp the score to [0, 1] range (max(0, min(1, score)))
- B. Raise an error if distance is outside expected range
- C. Log a warning but allow the unexpected value through
- D. Other (please describe)

**Recommended:** A - Defensive: clamp to [0, 1] so the UI always gets valid percentages, even if Chroma behaves unexpectedly.

[Answer]: A — Compute score = max(0.0, min(1.0, 1.0 - distance)) from Chroma's cosine distance, returning passages best-first (highest score first), each with rule_id, title, text, source, and score (at most TOP_K passages).

---

## Question 3: Rule ID matching strictness
When finding rule IDs in the reply, should we match variations like "fin-001" (lowercase) or "FIN 001" (space instead of hyphen)?

**Options:**
- A. Exact match only: capital letters, hyphen, three digits (FIN-001)
- B. Case-insensitive match (FIN-001, fin-001, Fin-001)
- C. Flexible: match with or without hyphen (FIN-001, FIN001)
- D. Other (please describe)

**Recommended:** A - The handbook uses exact format consistently, and the RULE_ID pattern already enforces this. Gemini follows the format in the passages we give it.

[Answer]: A — Exact case-sensitive match using the given RULE_ID pattern in handbook_search.py, in plain Python with no AI call.

---

## Question 4: Multiple mentions of same rule
If the reply mentions FIN-001 three times, should `found_rule_ids()` return it once or three times?

**Options:**
- A. Once only (deduplicated list, preserving first mention order)
- B. Three times (all mentions in order)
- C. Once, but track mention count in metadata
- D. Other (please describe)

**Recommended:** A - Citations are unique sources. The order of first mention matters for display, but repeating the same ID clutters the list.

[Answer]: A — Each ID once in a deduplicated list, preserving the order the reply first names it, keeping only IDs present in passages.

---

## Question 5: Empty search results
If the handbook search returns zero passages (index empty or error), what should `found_rule_ids()` return?

**Options:**
- A. Empty list (no passages = no valid rule IDs)
- B. All rule IDs mentioned in the reply (assume they're all valid)
- C. Raise an exception
- D. Other (please describe)

**Recommended:** A - Consistent with the guardrail: only show IDs the search found. No passages = no found IDs.

[Answer]: A — Return [] when passages is empty. Also in search(): return [] only if a valid search finds nothing; if the index hasn't been built yet, let open_collection() raise its FileNotFoundError ("run build_index.py") without catching or hiding it.

---

## Assumptions

1. **Handbook format is stable:** Each rule starts with `### **RULE-ID Title**` as the heading pattern matches, and rules don't have sub-headings within them.

2. **Chroma returns cosine distance:** The collection uses `"hnsw:space": "cosine"`, so `query()` returns cosine distances in the range [0, 2], where 0 is identical and 2 is opposite.

3. **TOP_K is sufficient:** Five passages are enough context for Gemini to answer most questions. Handler.py already truncates if needed.

4. **Rule IDs are unique:** No two rules share the same ID in the handbook (this is true for the saved copy).

5. **Text encoding is UTF-8:** The handbook uses rupee symbols (₹) and other Unicode, which Python's default UTF-8 handling supports.
