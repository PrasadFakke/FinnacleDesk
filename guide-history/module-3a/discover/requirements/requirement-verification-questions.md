# Requirements Verification Questions - Module 3a

## Q1: CSV reading approach
When the tool reads `data/expense_claims.csv`, should it:
- **A) Read it fresh on every call** (simpler, always current, matches the small dataset)
- B) Load it once at server startup and cache it
- C) Use a database connection
- D) Other (please describe)

**Recommended: A** — The dataset is small (6 claims), and reading it fresh keeps the code simple and matches how `handbook_search.py` works.

[Answer]: A)

---

## Q2: Missing CSV file handling
If `data/expense_claims.csv` doesn't exist when the tool is called, should it:
- **A) Raise an error that the AI model sees** (tells the model the data is unavailable)
- B) Log the error and return an empty list
- C) Fail server startup instead
- D) Other (please describe)

**Recommended: A** — The model needs to know the tool failed so it can tell the user.

[Answer]: A)

---

## Q3: Date sorting for "newest first"
The CSV has `expense_date` (when the expense happened) and `submitted_on` (when the claim was filed). "Newest first" means:
- **A) Sort by expense_date descending** (when the money was spent)
- B) Sort by submitted_on descending (when the claim was filed)
- C) Sort by claim_id descending (they appear sequential)
- D) Other (please describe)

**Recommended: B** — "Newest" in a claims context usually means most recently submitted, which matters for tracking.

[Answer]: A)

---

## Q4: Field `decided_by` when empty
In the CSV, `decided_by` is blank for pending claims. The JSON should:
- **A) Include it as null** (matches Python's json.dumps behavior)
- B) Include it as empty string ""
- C) Omit the field entirely for pending claims
- D) Other (please describe)

**Recommended: A** — Standard JSON practice; the AI model can handle null.

[Answer]: B)

---

## Q5: Amount field format
The CSV shows amounts like `650` and `4200`. The JSON should return:
- **A) Numbers (650, 4200)** so the model can calculate
- B) Strings ("650", "4200") exactly as stored
- C) Formatted strings with currency ("₹650", "₹4,200")
- D) Other (please describe)

**Recommended: A** — Numbers let the model sum or compare amounts. The description will note they're in rupees.

[Answer]: A)

---

## Q6: Unknown employee behavior
The test expects an empty list for employee E999 (who doesn't exist in employees.csv). Should the tool:
- **A) Return an empty list** (the test expects this)
- B) Raise an error saying the employee is unknown
- C) Check employees.csv first to validate
- D) Other (please describe)

**Recommended: A** — Matches the test, and an empty list is a valid answer (some employees have no claims).

[Answer]: A)

---

## Assumptions

I'm assuming:
1. All claims in the CSV are valid (no data validation beyond matching employee_id)
2. The CSV has headers and uses standard comma separation
3. The tool returns all fields from the CSV for each claim
4. No pagination needed (the dataset is small)
5. The tool name `get_my_expense_claims` and zero-input requirement are fixed
6. Error messages should be clear enough for the AI model to relay to the user
