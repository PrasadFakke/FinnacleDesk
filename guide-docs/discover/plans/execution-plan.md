# Execution Plan — Module 5

## Files to Change

**1. `links.py`** (the only file that changes)
- Fill in `sign()`: import `hmac` and `hashlib`, create HMAC-SHA256, return as hex
- Fill in `make_token()`: join the three parts with dots, call `sign()`, append signature
- Fill in `check_token()`: parse and validate token format, verify signature with `hmac.compare_digest()`, check expiry, return appropriate tuple
- Fill in `record_decision()`: execute guarded UPDATE with WHERE clause on claim_id and status, return whether rowcount is 1

## Tests to Write

No new test files. The locked tests in `tests/test_module5.py` cover all four functions.

## Tests to Run

1. `uv run pytest tests/test_module5.py` — verify the four functions work correctly
2. `uv run pytest` — verify no earlier tests broke
3. `uv run approvals.py list` — verify a waiting claim shows with links
4. `uv run approvals.py decide "<approve-link>"` — verify decision records once
5. `uv run check.py` — verify code quality

## What We Will Not Do

- Change any file other than `links.py`
- Modify the locked test file `tests/test_module5.py`
- Add logging or debugging output to the functions
- Create web endpoints or CLI commands (already exist in given files)
- Validate that the key file exists or has the right permissions (approvals.py handles that)
- Add extra security features beyond the specified HMAC-SHA256 signature and constant-time comparison

## Implementation Notes

The four functions form one unit of work: creating and validating signed tokens, plus atomic decision recording. The signature functions (`sign` and `make_token`) are straightforward uses of Python's `hmac` module. The validation function (`check_token`) needs careful pattern matching and format checking before signature verification. The database function (`record_decision`) is a single SQL UPDATE with a guarded WHERE clause.
