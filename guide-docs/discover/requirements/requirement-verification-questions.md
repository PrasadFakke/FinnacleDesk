# Requirements Verification Questions — Module 5

## Question 1: Token format validation strictness
When checking a token's format in `check_token()`, how strict should the claim ID pattern be?

**Options:**
A. Accept any claim ID that starts with "EXP-" followed by digits (e.g., "EXP-0035", "EXP-123") ✓ **Recommended**
B. Accept only the exact format "EXP-" followed by exactly 4 digits (e.g., "EXP-0035" but not "EXP-123")
C. Accept any non-empty string before the first dot
D. Other (please describe)

**Why recommended:** The docstring says "claim IDs look like EXP-0035" which is an example pattern. The test uses "EXP-0035" and "EXP-0036", and approvals.py uses a regex `r"(EXP-\d+)\...."` that accepts any number of digits. This matches existing behavior.

**[Answer]: A)**

---

## Question 2: Expiry timestamp validation
When checking the expiry field in a token, should we validate that it's a reasonable Unix timestamp?

**Options:**
A. Accept any string of 1-12 digits as valid (per the docstring), even if unrealistic ✓ **Recommended**
B. Reject timestamps before 2000-01-01 or after 2100-01-01 as invalid
C. Reject negative numbers or zero
D. Other (please describe)

**Why recommended:** The docstring explicitly says "the expiry is digits" with no range restriction beyond "1 to 12 digits". The test shows values around 1.8 billion (year 2027). Keeping validation simple and trusting that approvals.py generates valid timestamps avoids false rejections.

**[Answer]: A)**

---

## Question 3: Empty or whitespace-only tokens
How should `check_token()` handle empty strings or whitespace-only tokens?

**Options:**
A. Return `("invalid", "", "")` for empty or whitespace-only input ✓ **Recommended**
B. Strip whitespace and process (but reject if empty after stripping)
C. Treat whitespace as a character and check the signature (will fail signature check)
D. Other (please describe)

**Why recommended:** The test `test_a_badly_formed_token_is_refused()` checks the empty string `""` and expects `("invalid", "", "")`. Rejecting early is simpler and matches the test expectation.

**[Answer]: A)**

---

## Question 4: Signature comparison edge case
When comparing signatures, what should happen if the token's signature part has the wrong length?

**Options:**
A. Pad or truncate to 64 characters before comparing with `hmac.compare_digest()` ✓ **Recommended**
B. Return "invalid" immediately without comparing
C. Let `hmac.compare_digest()` handle different lengths (it will return False)
D. Other (please describe)

**Why recommended:** `hmac.compare_digest()` safely handles strings of different lengths and returns False. Using it directly is simpler and maintains constant-time comparison properties. The validation already checks for 64 hex characters, so this is a defensive measure.

**[Answer]: C)**

---

## Question 5: Database transaction behavior in `record_decision()`
The docstring says `record_decision()` doesn't commit because approvals.py manages the transaction. Should the function verify it's inside a transaction?

**Options:**
A. No verification; trust that approvals.py calls it correctly ✓ **Recommended**
B. Check `conn.in_transaction` and raise an error if not in a transaction
C. Begin a savepoint for extra safety
D. Other (please describe)

**Why recommended:** The function is internal to the desk and only called from approvals.py's `decide()` function, which explicitly manages the transaction with BEGIN IMMEDIATE, COMMIT, and ROLLBACK. Adding checks would complicate the code without adding real safety. The locked tests don't check for this behavior.

**[Answer]: A)**

---

## Assumptions

1. **Character encoding:** All string inputs (claim_id, decision, token) are UTF-8 when converted to bytes for signing. Python 3 strings are Unicode, so `.encode("utf-8")` is the standard approach.

2. **Hexadecimal case:** The signature must be lowercase hex (per docstring "64 lower-case hexadecimal characters"). The `.hexdigest()` method returns lowercase by default.

3. **Decision values:** The only valid decision values are "approve" and "reject". The token format docstring shows these explicitly, and approvals.py's `DECISIONS` dict only maps these two.

4. **Row count interpretation:** A SQLite UPDATE that matches the WHERE clause but doesn't change data (because values are the same) still returns rowcount=1. However, our WHERE includes `status = 'manager_review'`, so if already decided, it returns 0.

5. **Thread safety:** The guarded UPDATE with `BEGIN IMMEDIATE` in approvals.py provides the necessary locking. `record_decision()` doesn't need additional locking.

6. **Validation order:** In `check_token()`, check format/structure first (cheapest), then signature (more expensive), then expiry (cheapest but only after signature is valid). This fails fast on malformed input.
