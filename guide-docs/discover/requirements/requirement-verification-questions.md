# Requirement Verification Questions - Module 2

## Q1: What should `split_into_rules()` do if the handbook text is malformed or empty?

**Options:**
- A) Return an empty list `[]`
- B) Raise a `ValueError` with a descriptive message
- C) Log a warning and return an empty list
- D) Other (please describe)

**Recommended:** A - Return an empty list. The caller (`build_index.py` main) already checks `if not rules` and exits with an error message.

[Answer]: A - Return an empty list `[]`. Also, each rule's text must run from the end of its heading (found with RULE_ID_PATTERN) to the start of the next rule heading or the end of the handbook, and any section without a valid rule ID should be skipped.


## Q2: How should `search()` handle the case where the Chroma collection doesn't exist or is empty?

**Options:**
- A) Raise `FileNotFoundError` as `open_collection()` does
- B) Return an empty list `[]`
- C) Let the exception from Chroma propagate
- D) Other (please describe)

**Recommended:** A - The given `open_collection()` already raises `FileNotFoundError` if the index is missing. We'll let that propagate since it's the expected behavior.

[Answer]:  A) Raise `FileNotFoundError` as `open_collection()` does

---

## Q3: When calculating the score from Chroma's cosine distance, what should we do if the distance is negative or greater than 2?

**Options:**
- A) Clamp the score to [0, 1] range using `max(0, min(1, score))`
- B) Leave the score as-is (potentially outside [0, 1])
- C) Raise an error since this indicates a problem
- D) Other (please describe)

**Recommended:** A - Clamp to [0, 1]. Cosine distance should be in [0, 2] range, but floating-point arithmetic can produce small violations. The requirement says "kept between 0 and 1".

[Answer]: A) Clamp the score to [0, 1] range using `max(0, min(1, score))`

---

## Q4: In `found_rule_ids()`, if the reply mentions the same rule ID multiple times, should it appear multiple times in the result?

**Options:**
- A) No, return each rule ID only once (deduplicated)
- B) Yes, return it each time it appears (with duplicates)
- C) Return it once, but only the first mention
- D) Other (please describe)

**Recommended:** A - Return each ID only once. The requirement says "in the order the reply first names them", which implies deduplication.

[Answer]: A - Return each rule ID only once, in the order the reply first names them, keeping only IDs that were returned in the search's passages. Plain Python only, no AI call.

---

## Q5: Should `found_rule_ids()` be case-sensitive when matching rule IDs?

**Options:**
- A) Yes, only match exact case (FIN-001, not fin-001)
- B) No, match case-insensitively and normalize to uppercase
- C) Match case-insensitively but preserve the case from the reply
- D) Other (please describe)

**Recommended:** A - Case-sensitive. The `RULE_ID` pattern in `handbook_search.py` explicitly matches capital letters `[A-Z]+-\d{3}`, and all handbook rules use uppercase IDs. Gemini should return proper IDs.

[Answer]: A) Yes, only match exact case (FIN-001, not fin-001)

---

## Q6: If Chroma returns fewer than TOP_K results (e.g., only 3 rules in the collection), what should `search()` return?

**Options:**
- A) Return all available results (fewer than TOP_K)
- B) Pad with empty passages to reach TOP_K
- C) Raise an error
- D) Other (please describe)

**Recommended:** A - Return all available results. The test says "assert len(passages) <= handbook_search.TOP_K", confirming it can be less.

[Answer]: A) Return all available results (fewer than TOP_K)

---

## Assumptions

1. **Handbook structure is consistent:** Each rule starts with a heading matching `RULE_ID_PATTERN` (e.g., `### **FIN-001 Meals**`). The cleaned markdown from `clean_markdown()` already normalized these headings.

2. **Rule text includes everything until the next heading:** A rule's text includes all paragraphs, lists, and content between its heading and the next rule's heading (or end of document).

3. **Chroma query returns results in best-first order:** The collection's `query()` method returns results sorted by distance (closest first).

4. **Gemini's embeddings are consistent:** The same text embedded as RETRIEVAL_DOCUMENT and RETRIEVAL_QUERY will have similar vectors, allowing cosine similarity to work correctly.

5. **The handbook has exactly 12 rules:** The test expects 12 rules, and the saved handbook has FIN-001 through FIN-011 plus AUTO-001 (12 total).
