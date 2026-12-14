# Requirements: Module 4 — decide_claim()

## Goal

Implement `decide_claim()` in `claim_rules.py` to enforce three expense claim rules in pure Python code. The function decides whether a claim is approved, refused, or needs manager review, based only on the data passed as arguments. This keeps the decision logic safe from prompt injection attacks that could fool an AI model.

## Functional Requirements

### FR-1: Meal limit check (FIN-001)
The claim amount must be at or below the meal limit for the employee's grade. The limits are:
- Grade 1: ₹1,500
- Grade 2: ₹2,000
- Grade 3: ₹2,500

If the grade has no known limit in the rules dict (for example, an empty grade or grade "4"), the claim goes to manager review. If the amount exceeds the limit for the known grade, the claim goes to manager review.

**Test:** Compare `claim["amount"]` against `rules["meal_limit"][claim["grade"]]`. Record what was compared with formatted rupee amounts.

### FR-2: Deadline check (FIN-003)
The expense date must be at most 30 calendar days old. An expense exactly 30 days old passes; 31 days old is refused.

**Test:** Parse `claim["expense_date"]` to a `datetime.date`, compute `(today - expense_date).days`, and refuse if greater than `rules["max_age_days"]`.

### FR-3: Duplicate detection (FIN-008)
A claim is a duplicate if an earlier claim from the same employee has the same vendor and expense date. Vendor names match ignoring capitals and extra spaces: "Cafe  Aroma" matches "CAFE AROMA".

**Test:** Build a set of normalized (vendor, date) pairs from `earlier_claims` once at the start. Normalize by stripping spaces, converting to lowercase, and collapsing multiple spaces to one. Check if the current claim's normalized (vendor, date) is in that set.

### FR-4: Decision logic
Apply the checks in this order:
1. Run all three checks (FIN-001, FIN-003, FIN-008) and record each in the checks list.
2. If the claim is a duplicate (FIN-008), refuse it with `decided_by: "FIN-008"`.
3. Else if the claim is past the deadline (FIN-003), refuse it with `decided_by: "FIN-003"`.
4. Else if any check failed (meal limit over or unknown grade), send to manager review with `decided_by: ""`.
5. Else all three checks passed: approve with `decided_by: "AUTO-001"`.

### FR-5: Return format
Return a dict with:
- `decision`: "refused", "manager_review", or "approved"
- `decided_by`: the rule ID that made the decision, or "" for manager review
- `checks`: a list of three dicts, one per rule, each with:
  - `rule_id`: "FIN-001", "FIN-003", or "FIN-008"
  - `name`: a short name for the rule
  - `checked`: a plain English description with formatted rupee amounts where relevant, e.g., "₹1,200 against the grade 3 limit of ₹2,500"
  - `passed`: True or False

## Guardrails

**G-1: Pure function**  
`decide_claim()` must not call an AI model, read files, query a database, or access the system clock. Everything it needs arrives as arguments. This makes it impossible for an attacker to inject instructions through receipt text.  
**Enforcement:** The function signature has only four parameters (claim, rules, earlier_claims, today), and the implementation uses only those values and standard library date/string operations.

**G-2: Conservative approval**  
Anything not clearly fine goes to manager review, never to approval. For example, a claim over the limit or a grade with no known limit.  
**Enforcement:** The decision logic checks every condition explicitly and defaults to manager review when a check fails but isn't a clear refusal reason.

**G-3: Efficient duplicate detection**  
Duplicate checking must be fast even with many earlier claims.  
**Enforcement:** Build a set of (vendor, date) pairs once from `earlier_claims`, so each duplicate check is a single O(1) lookup, not a loop.

**G-4: Date comparison correctness**  
Dates are compared as `datetime.date` objects, never as strings, to avoid errors like "2026-11-9" < "2026-11-10" being false in string comparison.  
**Enforcement:** Parse `claim["expense_date"]` with `datetime.date.fromisoformat()` before computing age.

## How Each Requirement Will Be Tested

- **FR-1 (meal limit):** `test_exactly_at_the_meal_limit_passes()`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval()`, `test_the_limit_depends_on_the_grade()`, `test_no_known_limit_for_the_grade_goes_to_the_manager()`
- **FR-2 (deadline):** `test_thirty_days_old_passes()`, `test_thirty_one_days_old_is_refused_by_fin_003()`
- **FR-3 (duplicate):** `test_a_duplicate_is_refused_by_fin_008()`, `test_same_vendor_on_another_day_is_not_a_duplicate()`
- **FR-4 (decision logic):** `test_a_claim_that_passes_all_three_rules_is_approved()`, `test_a_duplicate_wins_over_the_deadline()`
- **FR-5 (return format):** `test_each_check_says_what_was_compared()` and all tests that assert on `decision`, `decided_by`, and `checks`

Integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012` followed by `uv run ask.py "Yes, file it" --as E012` will return "Approved automatically (AUTO-001)".

Code quality: `uv run check.py` will pass (ruff linting and formatting).
