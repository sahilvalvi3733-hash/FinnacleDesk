# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py`
**Function:** `split_into_rules(text)`
**Change:** Fill the NotImplementedError with logic to parse the handbook into 12 rule dicts.
**Why:** This function prepares the handbook for embedding and indexing. It runs once when building the index.

### 2. `handbook_search.py`
**Function:** `search(question)`
**Change:** Fill the NotImplementedError with logic to find TOP_K closest passages using embeddings and Chroma.
**Why:** This is the core RAG retrieval step, called on every question that needs handbook context.

**Function:** `found_rule_ids(reply, passages)`
**Change:** Fill the NotImplementedError with logic to extract and filter rule IDs from the reply.
**Why:** This prevents hallucinated rule IDs from appearing as citations.

## Tests to Write

No new test files needed. The locked test file `tests/test_module2.py` already covers:
- Rule splitting: `test_the_handbook_splits_into_its_12_rules()`, `test_each_rule_has_its_id_title_and_text()`
- Search: `test_the_closest_rule_comes_first()`, `test_passages_are_best_first_with_all_their_fields()`
- ID filtering: `test_only_rule_ids_the_search_found_are_kept()`, `test_a_made_up_rule_is_never_shown_as_a_source()`
- Live test (skipped by default): `test_live_the_meal_question_finds_fin_001()`

## What Will Not Be Done

1. **No changes to given helpers:** `open_collection()`, `embed_question()`, the download, embedding, or storage logic remain unchanged.

2. **No UI changes:** The chat interface and CLI already display citations and confidence levels from Module 1.

3. **No new embedding model:** Continue using Gemini's `gemini-embedding-2` with the same task types (RETRIEVAL_DOCUMENT for passages, RETRIEVAL_QUERY for questions).

4. **No handler.py changes:** It already calls `search()` and `found_rule_ids()` correctly.

5. **No dependency changes:** `chromadb` stays at 1.5.9 as pinned.

## Order of Implementation

1. **First:** `split_into_rules()` - Needed to build the index before we can test search.
2. **Second:** `search()` - The retrieval logic that finds relevant passages.
3. **Third:** `found_rule_ids()` - The filter that prevents hallucinated citations.

This order matches the data flow: parse → embed & index → search → filter citations.
