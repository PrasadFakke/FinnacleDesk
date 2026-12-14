# Code Generation Plan — Module 5

## Step 1: Import required modules at the top of links.py
- [x] Add `import hmac` and `import hashlib` after the existing imports

## Step 2: Implement sign() function
- [x] Convert the payload string to UTF-8 bytes using `.encode("utf-8")`
- [x] Create an HMAC object using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the hexadecimal digest using `.hexdigest()` (returns lowercase by default)

## Step 3: Implement make_token() function
- [x] Build the payload by joining claim_id, decision, and str(expires_at) with dots
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the payload with the signature appended: `f"{payload}.{signature}"`

## Step 4: Implement check_token() function
- [x] Handle empty or whitespace-only tokens: return `("invalid", "", "")`
- [x] Split the token by dots; expect exactly 4 parts
- [x] Extract claim_id, decision, expiry_str, and provided_signature
- [x] Validate the format using a regex or manual checks:
  - claim_id matches pattern `EXP-\d+`
  - decision is either "approve" or "reject"
  - expiry_str is 1-12 digits
  - provided_signature is exactly 64 hexadecimal characters
- [x] If format is invalid, return `("invalid", "", "")`
- [x] Compute the expected signature by calling `sign()` on the first three parts joined by dots
- [x] Compare signatures using `hmac.compare_digest(expected, provided_signature)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Convert expiry_str to int and compare with now timestamp
- [x] If now >= expiry, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

## Step 5: Implement record_decision() function
- [x] Execute an UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters: (new_status, claim_id)
- [x] Get the cursor's rowcount attribute
- [x] Return `True` if rowcount == 1 (first click), `False` otherwise (already decided or not waiting)
- [x] Do not call `conn.commit()`

## Step 6: Run the locked tests
- [x] Run `uv run pytest tests/test_module5.py -v` to verify all tests pass
- [x] Fix any failures before proceeding

## Step 7: Run all tests
- [x] Run `uv run pytest` to ensure no earlier tests broke
- [x] Fix any failures

## Step 8: Run integration tests
- [x] Run `uv run approvals.py list` to see a waiting claim with links
- [x] Run `uv run approvals.py decide "<approve-link>"` to test decision recording
- [x] Run the same decide command again to verify "already recorded" message
- [x] Run `uv run check.py` to verify code quality
