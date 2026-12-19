# Requirements - Module 2: RAG over the Handbook

## Goal

Enable FinnacleDesk to answer Finance policy questions by retrieving relevant handbook rules and citing only the sources the search actually found. This prevents hallucinated rule IDs (like FIN-099) from appearing as citations.

## Functional Requirements

### FR1: Parse handbook into searchable rules
**What:** `split_into_rules(text)` in `build_index.py` splits the cleaned handbook text into 12 individual rule passages.

**How:** Each rule starts with a heading matching `RULE_ID_PATTERN` (e.g., `### **FIN-001 Meals**`). Extract the rule_id (FIN-001) and title (Meals) from the heading. The rule's text runs from after the heading to the start of the next rule's heading (or end of handbook), including all content (paragraphs, blockquotes, lists). Return a list of dicts with keys: `rule_id`, `title`, `text`, and `full_content` (formatted as `"{rule_id} {title}\n\n{text}"`).

**Test:** `test_the_handbook_splits_into_its_12_rules()` checks we get 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 has "Meals" as title, "2,500" in its text, and doesn't swallow FIN-003's content.

### FR2: Search by semantic similarity
**What:** `search(question)` in `handbook_search.py` finds the TOP_K (5) closest handbook passages to the question.

**How:** Use `embed_question()` to convert the question to a vector (Gemini embedding with RETRIEVAL_QUERY task type). Use `open_collection()` to get the Chroma collection. Call `collection.query()` with the question embedding and `n_results=TOP_K`. For each result, calculate score as `max(0.0, min(1.0, 1.0 - distance))` where distance is Chroma's cosine distance. Return passages sorted best-first (highest score first), each with keys: `rule_id`, `title`, `text`, `source`, and `score`.

**Test:** `test_the_closest_rule_comes_first()` and `test_passages_are_best_first_with_all_their_fields()` verify correct ordering, score range [0, 1], and all required fields present.

### FR3: Filter out made-up rule IDs
**What:** `found_rule_ids(reply, passages)` in `handbook_search.py` returns only the rule IDs that both (1) the reply mentions and (2) the search found.

**How:** Use the `RULE_ID` regex pattern to find all rule IDs in the reply text (exact case-sensitive match: capital letters, hyphen, three digits). Keep only IDs that appear in the `rule_id` field of at least one passage. Return them deduplicated, in the order the reply first mentions each one. If passages is empty, return an empty list.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` checks that FIN-099 (made-up) is filtered out while FIN-001 (found) is kept. `test_a_made_up_rule_is_never_shown_as_a_source()` verifies the full integration: the handler's citations list excludes FIN-099.

## Guardrails

### G1: No hallucinated citations
**Risk:** Gemini may reference rule IDs that don't exist (e.g., FIN-099) or weren't in the search results.

**Prevention:** `found_rule_ids()` acts as a filter between Gemini's reply and the displayed citations. Only IDs present in `passages` (the actual search results) can appear in the returned list. Handler.py uses this filtered list to build the citations shown to users.

**Enforcement:** The locked test `test_a_made_up_rule_is_never_shown_as_a_source()` simulates a reply mentioning both a real rule (FIN-001) and a fake one (FIN-099). The test fails if FIN-099 appears in the response's citations list.

### G2: Preserve index consistency
**Risk:** Modifying how embeddings are generated or stored could break existing indexes.

**Prevention:** We only fill in `split_into_rules()`. The embedding (Gemini with `types.Content` and task type RETRIEVAL_DOCUMENT) and storage (Chroma with cosine distance) remain unchanged. `chromadb` stays pinned at 1.5.9.

**Enforcement:** `build_index.py` ends with "Rules indexed: 12" - any change to rule splitting is visible in the count. The locked tests use a fake embedder and throwaway collection, so they're immune to index changes.

### G3: Score integrity
**Risk:** Unexpected distance values from Chroma (negative or > 2) could produce invalid scores.

**Prevention:** Clamp the score calculation: `max(0.0, min(1.0, 1.0 - distance))`. This ensures scores are always in [0, 1], which the UI expects for display.

**Enforcement:** Test `test_passages_are_best_first_with_all_their_fields()` asserts `all(0.0 <= s <= 1.0 for s in scores)`.

## How Requirements Will Be Tested

1. **Unit tests:** Run `uv run pytest tests/test_module2.py`. All tests pass except the live test (which is skipped without `RUN_LIVE=1`).

2. **Index building:** Run `uv run build_index.py`. Output ends with "Rules indexed: 12".

3. **Real question:** Run `uv run ask.py "What is my meal limit?" --as E012`. Response cites FIN-001, and citations list only contains FIN-001 or other rules the reply actually names.

4. **Made-up rule:** Run `uv run ask.py "What does rule FIN-099 say?" --as E012`. Response shows no citation for FIN-099 (the reply should say it doesn't exist, with no sources listed).

5. **Code quality:** Run `uv run check.py`. Every line passes.
