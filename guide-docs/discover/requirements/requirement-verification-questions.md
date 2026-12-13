# Requirement Verification Questions: Module 4

## Question 1: What happens when a grade isn't in the meal_limit dictionary?

For example, an employee with grade "4" or an empty grade "". 

**Options:**
- A. Refuse the claim (decided_by "FIN-001")
- B. Send to manager_review (decided_by "")
- C. Use a default limit like the grade 1 limit
- D. Other (please describe)

**Recommended:** B. Send to manager_review (decided_by "")

**Why:** The task rules say "anything not clearly fine goes to manager_review, never to approval", and an unknown grade isn't clearly fine.

[Answer]: B) 

---

## Question 2: How should vendor normalization work for duplicate detection?

The task says "comparing vendors without regard to capitals or extra spaces". 

**Options:**
- A. Lowercase and collapse all whitespace to single spaces: "Cafe  Aroma" → "cafe aroma"
- B. Lowercase and remove all whitespace: "Cafe  Aroma" → "cafearoma"
- C. Keep one space between words but normalize case: "Cafe  Aroma" → "cafe aroma"
- D. Other (please describe)

**Recommended:** A. Lowercase and collapse all whitespace to single spaces

**Why:** This matches how people naturally think of vendor names as "the same" while keeping the structure readable in checks.

[Answer]: A)

---

## Question 3: For the deadline check, is "30 days old" inclusive or exclusive?

The task says "an expense at most max_age_days old passes (30 days passes, 31 fails)".

**Options:**
- A. If (today - expense_date).days <= 30, it passes
- B. If (today - expense_date).days < 30, it passes
- C. Other (please describe)

**Recommended:** A. If (today - expense_date).days <= 30, it passes

**Why:** The example "(30 days passes, 31 fails)" clearly means 30 is the last day that passes.

[Answer]: A)

---

## Question 4: What order should the checks appear in the checks list?

The task says "The three rules, in this order: FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicate".

**Options:**
- A. Always in declaration order: FIN-001, FIN-003, FIN-008
- B. In the order they're evaluated (stop early if one fails)
- C. Other (please describe)

**Recommended:** A. Always in declaration order: FIN-001, FIN-003, FIN-008

**Why:** The tests expect `[c["rule_id"] for c in result["checks"]] == ["FIN-001", "FIN-003", "FIN-008"]`, so all three checks must always be present in that order.

[Answer]: A)

---

## Question 5: What should the "checked" field contain for each rule?

The test says "each check says what was compared". 

**Options:**
- A. The actual values: "₹2600 against limit ₹2500 for grade 3"
- B. A description without the values: "Amount compared to grade limit"
- C. The values in a plain format: "2600 against 2500 for grade 3"
- D. Other (please describe)

**Recommended:** C. The values in a plain format: "2600 against 2500 for grade 3"

**Why:** It's concrete enough to verify in a test, simple to format, and readable. We're not writing for end users here, just for the test to confirm the right comparison happened.

[Answer]: D) What was compared in plain words, with amounts formatted as whole rupees with commas, e.g., "₹1,200 against the grade 3 limit of ₹2,500".

---

## Question 6: Should decide_claim validate that claim fields exist and are the right type?

For example, checking that expense_date is a string in YYYY-MM-DD format, or that amount is a number.

**Options:**
- A. Yes, validate and return manager_review for bad data
- B. No, assume the caller (claim_decision.py) has already validated
- C. Yes, validate but raise an exception for bad data
- D. Other (please describe)

**Recommended:** B. No, assume the caller has already validated

**Why:** The docstring describes the contract, and the task emphasizes keeping decide_claim pure and simple. claim_decision.py already constructs the claim dict with the right types.

[Answer]: B)

---

## Assumptions

Based on the code I've read and the tests:

1. **expense_date arrives as a string** in "YYYY-MM-DD" format and needs to be parsed to a date object for comparison.

2. **earlier_claims is a list of dicts** where each has at least "vendor" and "expense_date" (also a string).

3. **The duplicate check comes first in the decision logic** even though it's listed third in checks, because the task says "a duplicate wins over the deadline" (test_a_duplicate_wins_over_the_deadline).

4. **All three checks are always performed and recorded**, even if the claim will be refused or sent to manager_review.

5. **The "checked" field should be human-readable** enough that someone reviewing the decision understands what was compared.

6. **Vendors in earlier_claims might have trailing/leading spaces** so we need to strip them before normalizing.
