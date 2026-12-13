# Execution Plan - Module 2: RAG over the Handbook

## Files to Modify

### 1. `build_index.py`
**Function:** `split_into_rules(text)` (line ~60)

**Current state:** Raises `NotImplementedError`

**Changes:**
- Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings with their positions
- For each match, extract `rule_id` (group 1) and `title` (group 2)
- Extract `text` from the end of current heading to the start of next heading (or end of document)
- Strip leading/trailing whitespace from text
- Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with keys: `rule_id`, `title`, `text`, `full_content`
- Return empty list if no matches found

**Why:** This parses the handbook into individual rule passages that can be embedded separately. Each rule becomes one vector in the index.

---

### 2. `handbook_search.py`
**Function:** `search(question)` (line ~52)

**Current state:** Raises `NotImplementedError`

**Changes:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the Chroma collection
- Query the collection: `collection.query(query_embeddings=[question_vector], n_results=TOP_K)`
- Extract results from the query response (Chroma returns: ids, distances, metadatas, documents)
- For each result, build a dict with:
  - `rule_id`, `title`, `text`, `source` from metadata
  - `score` calculated as `max(0, min(1, 1 - distance))` (clamped to [0, 1])
- Return the list of passage dicts
- If collection is empty or returns fewer than TOP_K, return all available results

**Why:** This finds handbook passages semantically similar to the question, so Gemini can answer from the handbook instead of its training data.

---

### 3. `handbook_search.py`
**Function:** `found_rule_ids(reply, passages)` (line ~65)

**Current state:** Raises `NotImplementedError`

**Changes:**
- Create a set of rule IDs from passages: `found_ids = {p["rule_id"] for p in passages}`
- Use `RULE_ID.findall(reply)` to find all rule IDs mentioned in the reply
- Filter to keep only IDs that are in `found_ids`
- Deduplicate while preserving order (use a dict or list+set pattern)
- Return the filtered, deduplicated list

**Why:** This prevents the desk from citing made-up rules. Only rules the search actually found can appear as sources.

---

## Tests to Run

### During development:
- `uv run pytest tests/test_module2.py -v` - run all unit tests (live test skipped)
- `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v` - verify splitting works
- `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v` - verify search scoring

### After all functions are complete:
1. `uv run pytest tests/test_module2.py` - all tests pass
2. `uv run build_index.py` - builds index with 12 rules
3. `uv run ask.py "What is my meal limit?" --as E012` - check FIN-001 is cited
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` - check FIN-099 is not cited
5. `uv run check.py` - all system checks pass

---

## What We Will NOT Do

- **No changes to the given helpers:** `download_handbook()`, `clean_markdown()`, `embed_passages()`, `build_index()`, `open_collection()`, `embed_question()` remain unchanged
- **No changes to handler.py:** The search integration is already complete
- **No changes to the locked test file:** `tests/test_module2.py` is locked
- **No changes to UI or main.py:** Out of scope for this module
- **No new dependencies:** Use only what's already in `pyproject.toml`
- **No index format changes:** Keep using Chroma with cosine distance as already configured

---

## Order of Implementation

1. **First: `split_into_rules()`** - This is the foundation. Without it, we can't build the index.
2. **Second: `search()`** - Once the index exists, we need to query it.
3. **Third: `found_rule_ids()`** - Finally, filter the citations based on search results.

This order allows testing each piece independently with the given unit tests.
