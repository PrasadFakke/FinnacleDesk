# Execution Plan: Module 4

## Files to Change

### 1. `claim_rules.py`
**What:** Fill in the `decide_claim()` function body.

**Why:** This is the only file we're changing for this module. The function is currently a stub that raises `NotImplementedError`.

**How:** 
- Parse the expense_date string to a datetime.date
- Build a set of normalized (vendor, date) pairs from earlier_claims for O(1) duplicate lookup
- Run all three checks and collect results in a list
- Apply decision logic based on which checks passed/failed
- Return the decision dict with decision, decided_by, and checks

## Tests to Write

No new test files. We will run the existing locked tests in `tests/test_module4.py` and verify they pass.

**Tests to run:**
1. `uv run pytest tests/test_module4.py` — the 11 tests for decide_claim()
2. `uv run pytest` — all tests including earlier modules
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` — integration test through the chat API
4. `uv run check.py` — code quality (ruff linting and formatting)

## What We Will Not Do

- **Not changing** `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, or `handler.py` — these are given and already work
- **Not changing** `tests/test_module4.py` — it's locked
- **Not adding** validation inside `decide_claim()` for malformed inputs — we assume the caller passes clean data
- **Not adding** new features like logging, metrics, or configuration — this module has one deliverable: `decide_claim()`

## Order of Work

This is a single unit of work:
1. Implement `decide_claim()` in `claim_rules.py`
2. Run tests and verify all pass
3. Fix any issues found
4. Run code quality check
