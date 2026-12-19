# Code Generation Plan - Module 2

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Use `RULE_ID_PATTERN.finditer()` to find all rule headings in the text
- [x] For each match, extract rule_id (group 1) and title (group 2)
- [x] Calculate text slice: from end of current heading to start of next heading (or end of handbook for last rule)
- [x] Strip whitespace from each rule's text
- [x] Build dict with keys: `rule_id`, `title`, `text`, `full_content` (formatted as `"{rule_id} {title}\n\n{text}"`)
- [x] Return list of dicts in handbook order

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the question vector
- [x] Call `open_collection()` to get the Chroma collection (let FileNotFoundError propagate if index missing)
- [x] Call `collection.query(query_embeddings=[question_vector], n_results=TOP_K)`
- [x] Extract results from query response (ids, distances, metadatas)
- [x] For each result, build a passage dict with rule_id, title, text, source from metadata
- [x] Calculate score as `max(0.0, min(1.0, 1.0 - distance))` for each passage
- [x] Return list of passages, already sorted best-first by Chroma

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Return empty list immediately if passages is empty
- [x] Extract all rule IDs from reply using `RULE_ID.findall(reply)`
- [x] Build a set of rule IDs present in passages for fast lookup
- [x] Filter reply IDs to keep only those in the passages set
- [x] Deduplicate while preserving order (use dict.fromkeys() or manual tracking)
- [x] Return filtered list

## Step 4: Run tests
- [x] Run `uv run pytest tests/test_module2.py -v` and verify all tests pass (except skipped live test)

## Step 5: Build the index
- [x] Run `uv run build_index.py` and verify output ends with "Rules indexed: 12"

## Step 6: Test real questions via CLI
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify FIN-001 citation
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012` and verify no FIN-099 citation

## Step 7: Run code quality checks
- [x] Run `uv run check.py` and verify every line passes
