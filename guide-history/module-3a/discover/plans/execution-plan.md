# Execution Plan - Module 3a

## Files to Add or Change

**Add: None**

**Change:**
1. `finnacle_mcp_server/server.py` — Add the `get_my_expense_claims` tool after the existing `search_handbook` tool, following the same pattern.

## Tests to Write

No new test files. The module uses the locked tests in `tests/test_module3a.py`, which are already complete.

## What We Will Not Do

- Not changing `mcp_runtime.py` — it already passes `asker_id` in metadata
- Not changing the test file `tests/test_module3a.py` — it's locked
- Not creating a claims module or helper file — the tool is simple enough to live directly in `server.py`
- Not adding pagination — the dataset is small and the requirements don't ask for it
- Not validating employees against `employees.csv` — an unknown employee just gets an empty list
- Not caching the CSV data — we read it fresh on each call (simpler, always current)
- Not adding any other tools or features beyond `get_my_expense_claims`

## Work Units

This module has one unit of work:
1. Add the `get_my_expense_claims` tool to `finnacle_mcp_server/server.py`, test it with pytest and tools_check.py, then run check.py
