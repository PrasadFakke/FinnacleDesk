# Requirements — Module 5

## Goal

Fill in four functions in `links.py` that create and validate HMAC-SHA256 signed approval tokens, and record manager decisions atomically so only the first click counts.

## Functional Requirements

**R1. Create a signature (sign function)**  
The `sign()` function takes a payload string and a secret key, and returns the HMAC-SHA256 signature as 64 lowercase hexadecimal characters. This signature proves the payload hasn't been tampered with.

**R2. Create a signed token (make_token function)**  
The `make_token()` function assembles a token in the format `claim_id.decision.expires_at.signature`, where the signature covers the first three parts joined by dots.

**R3. Validate a token (check_token function)**  
The `check_token()` function examines a token and returns `(outcome, claim_id, decision)`:
- Returns `("invalid", "", "")` if the token has the wrong format (claim ID not matching EXP-\d+, decision not "approve" or "reject", expiry not 1-12 digits, signature not 64 hex characters), or if the signature doesn't match
- Returns `("expired", claim_id, decision)` if the current time is at or after the expiry timestamp
- Returns `("ok", claim_id, decision)` if the token is well-formed, correctly signed, and not yet expired

**R4. Record a decision atomically (record_decision function)**  
The `record_decision()` function updates a claim's status and decided_by field only if the claim is still in `manager_review` status. It returns `True` if this was the first click (the UPDATE changed a row), or `False` if someone already decided (the UPDATE changed nothing).

## Guardrails

**G1. Signature forgery must fail**  
Any change to a token's claim ID, decision, or expiry breaks the signature. The signature check uses `hmac.compare_digest()` instead of `==` so the comparison takes constant time, preventing timing attacks that could reveal how much of a forged signature matched.

**G2. Expired links must be rejected**  
A token whose expiry timestamp is at or before the current time returns "expired", not "ok". This prevents decisions after a manager has lost access to the link.

**G3. Race conditions must not create duplicate decisions**  
If a manager clicks Approve twice, or Approve and then Reject, or two managers click different links at the same moment, only the first click records a decision. This is enforced by a single guarded UPDATE statement with `WHERE status = 'manager_review'`. The row count tells whether this click was first. No separate read-then-write, because two threads could both read "manager_review" and both try to write.

**G4. The secret key must never leak**  
The key is never printed, logged, or committed. It stays in memory inside `links.py` functions and is passed in from `approvals.py`. The file `data/approval.key` is already in `.gitignore`.

**G5. Transaction ownership stays with the caller**  
The `record_decision()` function runs inside a transaction that `approvals.py` manages. It executes the UPDATE but does not commit or rollback; the caller decides whether to commit.

## How Each Requirement Will Be Tested

**R1 test:** `test_the_signature_is_hmac_sha256_in_hex()` calls `sign()` with a known payload and key, and checks that the result matches the expected HMAC-SHA256 hex digest. It also verifies that different payloads and different keys produce different signatures, and that every character in the output is a hex digit.

**R2 test:** `test_a_good_link_works()` calls `make_token()` and verifies the returned token starts with the claim ID and decision, has three dots, and passes `check_token()` with outcome "ok".

**R3 test:** Multiple tests:
- `test_a_changed_letter_is_refused()` changes one character in the claim ID, decision, expiry, or signature and expects "invalid"
- `test_a_link_signed_with_another_key_is_refused()` creates a token with a different key and expects "invalid"
- `test_a_badly_formed_token_is_refused()` passes empty strings, tokens with the wrong number of parts, and nonsense, expecting "invalid"
- `test_an_expired_link_is_refused()` creates a token with an expiry in the past and expects "expired"

**R4 test:** Multiple tests:
- `test_the_first_click_records_the_decision()` calls `record_decision()` and verifies it returns `True` and updates the status and decided_by fields
- `test_a_second_click_changes_nothing()` calls `record_decision()` twice with different statuses and verifies the second call returns `False` and the status stays as the first decision
- `test_a_claim_that_is_not_waiting_is_never_changed()` sets a claim to "refused" status and verifies `record_decision()` returns `False` and leaves the status unchanged

**Integration tests:**
- `uv run approvals.py list` shows a waiting claim with Approve and Reject links
- `uv run approvals.py decide "<link>"` prints "Decision recorded: approved", and running it again prints "Decision already recorded"
- `uv run pytest` passes all tests including earlier modules
- `uv run check.py` passes
