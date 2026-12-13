# Code Generation Plan - Module 3a

## Steps

- [x] **Step 1:** Create the `GetMyExpenseClaimsInput` Pydantic model with no fields (empty class body), following the pattern of `SearchHandbookInput`

- [x] **Step 2:** Define the `get_my_expense_claims` tool function with the `@mcp.tool()` decorator, `ctx: Context` parameter, and return type `str`

- [x] **Step 3:** Write the tool's docstring describing what it returns, the 8 fields (claim_id, employee_id, expense_date, vendor, category, amount in rupees as number, status, decided_by, submitted_on), date format (YYYY-MM-DD), and that it takes no input

- [x] **Step 4:** Inside the tool, read the asker_id using `asker_id_from(ctx)` and raise an error if it's None, with a message stating "No asker_id in request metadata"

- [x] **Step 5:** Read `data/expense_claims.csv` using Python's `csv.DictReader`, handling FileNotFoundError with a clear error message

- [x] **Step 6:** Filter the claims where `employee_id` matches the asker_id

- [x] **Step 7:** Convert each claim's `amount` field from string to int

- [x] **Step 8:** Handle empty `decided_by` field by keeping it as empty string (as the CSV stores it)

- [x] **Step 9:** Sort the filtered claims by `expense_date` descending (newest first)

- [x] **Step 10:** Return the claims list as JSON using `json.dumps(claims, ensure_ascii=False)`

- [x] **Step 11:** Add a log statement at the start: `logger.info("get_my_expense_claims called by %s", asker_id)`

- [x] **Step 12:** Validate that the input model is instantiated (even though it's empty) to match the pattern of `search_handbook`

- [x] **Step 13:** Run `uv run pytest tests/test_module3a.py` and verify all tests pass

- [x] **Step 14:** Run `uv run tools_check.py --as E017` and verify it lists only EXP-0033

- [x] **Step 15:** Run `uv run tools_check.py --as E012` and verify it lists EXP-0031 and EXP-0027 in that order

- [x] **Step 16:** Run `uv run check.py` and verify every line passes
