# Code Generation Plan - Module 2: RAG over the Handbook

## Step 1: Implement `split_into_rules()` in build_index.py
- [x] Read the current function location and signature
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings
- [x] Create a list to collect matches with their positions
- [x] For each match, extract rule_id (group 1) and title (group 2)
- [x] Calculate text boundaries: from end of current heading to start of next (or end of document)
- [x] Extract and strip the text for each rule
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Create dict with rule_id, title, text, full_content for each rule
- [x] Return the list of rule dicts
- [x] Run test: `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v`
- [x] Run test: `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text -v`

## Step 2: Implement `search()` in handbook_search.py
- [x] Read the current function location and signature
- [x] Call `embed_question(question)` to get the query vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query collection: `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- [x] Extract ids, distances, and metadatas from query results
- [x] Build result list by iterating through results
- [x] For each result, extract metadata fields: rule_id, title, text, source
- [x] Calculate score as `max(0, min(1, 1 - distance))` (clamped to [0, 1])
- [x] Create passage dict with metadata fields plus score
- [x] Return list of passage dicts
- [x] Run test: `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v`
- [x] Run test: `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields -v`

## Step 3: Implement `found_rule_ids()` in handbook_search.py
- [x] Read the current function location and signature
- [x] Create set of found IDs: `{p["rule_id"] for p in passages}`
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs from reply
- [x] Filter to keep only IDs that exist in the found set
- [x] Deduplicate while preserving order (dict.fromkeys() or manual list+set)
- [x] Return filtered list
- [x] Run test: `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v`
- [x] Run test: `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source -v`

## Step 4: Run all unit tests
- [x] Run: `uv run pytest tests/test_module2.py -v`
- [x] Verify all tests pass except live test (skipped)
- [x] Check output shows "passed" for all 6 non-live tests

## Step 5: Build the index
- [x] Run: `uv run build_index.py`
- [x] Verify output ends with "Rules indexed: 12"
- [x] Check that `chroma_data/` directory is created

## Step 6: Test with real questions via CLI
- [x] Run: `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify response includes FIN-001 in citations
- [x] Check that all cited rules appear in the reply text
- [x] Run: `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify FIN-099 does NOT appear in citations (made-up rule)

## Step 7: Run full system check
- [x] Run: `uv run check.py`
- [x] Verify all checks pass (every line shows "✓" or "PASS")
- [x] Review any failures and fix

## Step 8: Prepare test report
- [x] Quote the pytest summary line showing all tests passed
- [x] Quote the "Rules indexed: 12" line from build_index.py output
- [x] Quote the citations from the meal limit question
- [x] Quote the lack of FIN-099 citation from the made-up rule question
- [x] Quote the check.py final summary
