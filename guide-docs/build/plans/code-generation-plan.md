# Code Generation Plan: Module 4

## Steps

- [x] **Step 1:** Import datetime at the top of `claim_rules.py` if not already imported

- [x] **Step 2:** Create a helper function `_normalize_vendor(vendor: str) -> str` that strips, lowercases, and collapses whitespace

- [x] **Step 3:** Create a helper function `_rupees(amount: float) -> str` that formats amounts as "₹1,200" or "₹2,500" (whole rupees with comma thousands separator)

- [x] **Step 4:** Parse `claim["expense_date"]` to a datetime.date object using `date.fromisoformat()`

- [x] **Step 5:** Build the duplicate detection set: iterate over `earlier_claims`, normalize each vendor, and add (normalized_vendor, expense_date) tuples to a set

- [x] **Step 6:** Implement FIN-001 check (meal limit):
  - Get the employee's grade from the claim
  - Look up the limit in `rules["meal_limit"]` for that grade
  - If grade not in the dict, mark check as failed (passed=False)
  - Otherwise compare amount <= limit and mark check accordingly
  - Create the check dict with rule_id, name, checked (formatted comparison), and passed

- [x] **Step 7:** Implement FIN-003 check (deadline):
  - Calculate age in days: `(today - expense_date).days`
  - Compare age <= `rules["max_age_days"]`
  - Create the check dict with rule_id, name, checked (describing the age and limit), and passed

- [x] **Step 8:** Implement FIN-008 check (duplicate):
  - Normalize the claim's vendor
  - Check if (normalized_vendor, claim["expense_date"]) is in the duplicate set
  - Create the check dict with rule_id, name, checked (describing what was looked for), and passed (True if NOT a duplicate)

- [x] **Step 9:** Build the checks list in order: [FIN-001 check, FIN-003 check, FIN-008 check]

- [x] **Step 10:** Apply decision logic:
  - If FIN-008 check failed (is a duplicate): decision="refused", decided_by="FIN-008"
  - Else if FIN-003 check failed (past deadline): decision="refused", decided_by="FIN-003"
  - Else if FIN-001 check failed (over limit or unknown grade): decision="manager_review", decided_by=""
  - Else all passed: decision="approved", decided_by="AUTO-001"

- [x] **Step 11:** Return the dict with decision, decided_by, and checks

- [x] **Step 12:** Run `uv run pytest tests/test_module4.py` and verify all 11 tests pass

- [x] **Step 13:** Run `uv run pytest` and verify all tests including earlier modules pass

- [x] **Step 14:** Run `uv run check.py` and verify all checks pass

- [x] **Step 15:** Run integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` and verify "Approved automatically (AUTO-001)"
