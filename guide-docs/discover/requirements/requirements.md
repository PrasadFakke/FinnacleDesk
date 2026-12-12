# Requirements - Module 2: RAG over the Handbook

## Goal
Implement three functions to enable retrieval-augmented generation (RAG) over the Finance handbook: parse the handbook into individual rules, search for relevant passages using vector similarity, and filter citations to show only rules the search actually found. This prevents the desk from citing made-up rule IDs like FIN-099.

## Functional Requirements

### FR1: Parse handbook into 12 separate rule passages
Implement `split_into_rules(text)` in `build_index.py` to split the cleaned handbook markdown into individual rules. Use the given `RULE_ID_PATTERN` regex to find headings like `### **FIN-001 Meals**`. Each rule dict contains:
- `rule_id`: the ID matched by group 1 (e.g., "FIN-001")
- `title`: the title matched by group 2 (e.g., "Meals")
- `text`: all content from the end of this rule's heading to the start of the next heading or end of document, with leading/trailing whitespace stripped
- `full_content`: formatted as `f"{rule_id} {title}\n\n{text}"` - this is what gets embedded

Return rules in handbook order. If the text is empty or has no matches, return an empty list (the caller checks this and exits).

**Test:** `tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` checks we get 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text` verifies FIN-001 has the correct title, contains "2,500", doesn't contain "FIN-003", and has properly formatted `full_content`.

---

### FR2: Find TOP_K closest passages using vector search
Implement `search(question)` in `handbook_search.py` to find the most relevant handbook passages. Use the given `embed_question()` to convert the question to a vector, then `open_collection()` to get the Chroma collection. Query the collection for TOP_K (5) results, using the question's embedding.

Each returned passage is a dict with:
- `rule_id`, `title`, `text`, `source`: copied from the passage's metadata
- `score`: relevance from 0 to 1, calculated as `1 - cosine_distance`, clamped to [0, 1] using `max(0, min(1, score))`

Return passages best-first (highest score first). If Chroma returns fewer than TOP_K results, return all available results. If the index doesn't exist, let `open_collection()` raise `FileNotFoundError`.

**Test:** `tests/test_module2.py::test_the_closest_rule_comes_first` checks that FIN-003 is first when the fake embedder points to it, with score > 0.99. `test_passages_are_best_first_with_all_their_fields` verifies scores are descending, all in [0, 1], all required fields present, and length <= TOP_K. Live test: `test_live_the_meal_question_finds_fin_001` checks FIN-001 is in the top 3 for "What is my meal limit?"

---

### FR3: Keep only rule IDs the search found, in reply order
Implement `found_rule_ids(reply, passages)` in `handbook_search.py` to extract rule IDs that meet both conditions:
1. The ID appears in the reply text (using the `RULE_ID` regex pattern `[A-Z]+-\d{3}`)
2. The ID is in the list of passages the search returned

Return IDs in the order the reply first mentions them, deduplicated (each ID appears only once). This is plain Python string processing - no AI call. Case-sensitive matching only.

**Test:** `tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` checks that when passages contain FIN-001 and FIN-003, and the reply mentions "FIN-099 and FIN-001... (FIN-001)", only FIN-001 is returned. `test_a_made_up_rule_is_never_shown_as_a_source` verifies end-to-end: when the reply cites both FIN-001 (found) and FIN-099 (not found), only FIN-001 appears in citations.

---

## Guardrails

### G1: Rule text must not include the next rule's heading
When extracting a rule's text in `split_into_rules()`, stop at the next heading that matches `RULE_ID_PATTERN`. This prevents FIN-001 from swallowing FIN-003's content, which would break the embeddings and make searches return incorrect passages.

**Test:** `tests/test_module2.py::test_each_rule_has_its_id_title_and_text` explicitly checks that FIN-001's text does not contain "FIN-003".

---

### G2: Never show made-up rule IDs as sources
If Gemini mentions a non-existent rule like FIN-099 (not in the handbook), `found_rule_ids()` must exclude it from the result. This ensures the desk only cites rules a finance team member can look up in the actual handbook.

**Test:** `tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source` checks that FIN-099 never appears in the citations list even when Gemini names it in the reply.

---

### G3: Scores must reflect true similarity
The score calculation `1 - cosine_distance` with clamping to [0, 1] ensures scores accurately represent how well a passage matches the question. A score of 0.99+ means nearly identical vectors (same semantic meaning), while 0.5 or below means weak similarity. This helps the confidence level ("verified" >= 0.7, "partial" < 0.7) work correctly.

**Test:** `tests/test_module2.py::test_the_closest_rule_comes_first` checks the best match has score > 0.99. `test_passages_are_best_first_with_all_their_fields` verifies all scores are in [0, 1] and descending order.

---

### G4: Only modify the three specified functions
The given parts of `build_index.py` (download, embedding, storage) and `handbook_search.py` (open_collection, embed_question) must not change. The locked test file `tests/test_module2.py` must not change. `handler.py`, `main.py`, and UI files are out of scope.

**Test:** Execution plan will document that only `split_into_rules()`, `search()`, and `found_rule_ids()` are modified.

---

## How Requirements Will Be Tested

1. **Unit tests:** `uv run pytest tests/test_module2.py` - all pass except the live test (skipped without RUN_LIVE=1).

2. **Build index:** `uv run build_index.py` - ends with "Rules indexed: 12".

3. **Real question test:** `uv run ask.py "What is my meal limit?" --as E012` - cites FIN-001, and citations list only contains rules mentioned in the reply.

4. **Made-up rule test:** `uv run ask.py "What does rule FIN-099 say?" --as E012` - shows no citation for FIN-099.

5. **System check:** `uv run check.py` - all checks pass.
