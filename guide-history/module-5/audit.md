# Module 5: Audit Trail

## Start, 2026-12-14T04:23:57Z
**Student said:** "FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4, claims that can't be approved automatically are marked for the manager's review. In this module the manager decides them, by opening an Approve or a Reject link and pressing Confirm.

Two things must be true, and both are enforced in code. A link can't be forged or altered: each one carries an HMAC-SHA256 signature made with a secret key that only the desk holds, so changing a single character breaks it. And only the first decision counts: if the manager clicks Approve twice, or Approve and then Reject, the second click changes nothing, even if both arrive at the same moment.

Those two pieces are mine: four functions in `links.py`.

These files are given and already work. Read them before you plan, and use them as they are:

- `links.py`: the four empty functions, `sign()`, `make_token()`, `check_token()` and `record_decision()`. Their docstrings are the contract, including the token's exact form.

- `approvals.py`: holds the secret key in `data/approval.key`, stores each link's expiry, and calls your functions. Its commands `uv run approvals.py list` and `uv run approvals.py decide "<link>"` test the links from the terminal.

- `approval_pages.py`: the manager's pages, `/manager` and `/approve`.

- `tests/test_module5.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

Fill in the four functions in `links.py`.

- Use Python's `hmac` and `hashlib` modules for the signature, and compare signatures with `hmac.compare_digest`, never `==`, so the time taken doesn't reveal how much of a forged signature was right.

- "First click wins" is one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`; its row count says whether this click was first. Don't read the status first and then write: two clicks at the same moment could both pass the read.

- `record_decision()` doesn't commit; `approvals.py` runs it inside its own transaction.

- Never print, log or commit the key. `data/approval.key` is already in `.gitignore`.

- Change only `links.py`.

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module5.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run approvals.py list` shows a waiting claim with an Approve and a Reject link (Sneha's RC-10, filed in Module 4's done checks). If the list is empty because you already decided that claim earlier in this module, don't file anything: quote the output you printed then. Only if no claim has been waiting at any point, file it first: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`.

4. `uv run approvals.py decide "<the Approve link>"` prints "Decision recorded: approved", and running it again prints "Decision already recorded".

5. `uv run check.py` passes every line.

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the four functions in `links.py`; suggest anything more at the end in one line instead of building it."
**Done:** Read the existing files (links.py with empty functions, approvals.py, approval_pages.py, test_module5.py) and the module 5 checklist.
**Decision:** Created guide-state.md and audit.md; ready to move to Requirements stage.

## Requirements (Discover), 2026-12-14T04:37:09Z
**Student said:** "I've answered all the questions. Please continue."
**Done:** Wrote requirements.md covering the four functions (sign, make_token, check_token, record_decision) with five guardrails (no signature forgery, expired links rejected, race-free decision recording, key never leaks, transaction ownership).
**Decision:** Waiting for student approval of requirements.md.

## Requirements approved, 2026-12-14T04:40:47Z
**Student said:** "proceed"
**Done:** Requirements approved.
**Decision:** Moving to Execution plan stage.

## Execution plan, 2026-12-14T04:42:18Z
**Student said:** "proceed"
**Done:** Wrote execution-plan.md: change only links.py, fill in four functions, run five test commands, one unit of work.
**Decision:** Moving to Code generation plan stage.

## Code generation plan, 2026-12-14T04:43:17Z
**Student said:** "proceed"
**Done:** Wrote code-generation-plan.md: 8 steps with checkboxes covering imports, four functions, and all test runs.
**Decision:** Moving to Code and test run stage.

## Code and test run, 2026-12-14T05:17:01Z
**Student said:** "proceed"
**Done:** Implemented all four functions (sign, make_token, check_token, record_decision) in links.py. Tests: 9/9 Module 5 tests pass, 59/59 total tests pass, approval links work (decision records once, second click changes nothing), check.py 9/9 pass.
**Decision:** Waiting for student to review done checks before Finish stage.

## Finish, 2026-12-14T05:17:24Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 5: the manager decides"."
**Done:** Module 5 complete. Filled in four functions in links.py that create and validate HMAC-SHA256 signed approval tokens and implement "first click wins" decision recording. All requirements met: tokens use correct format with 64-hex signature, signatures verified with constant-time comparison, expired links rejected, race-free database updates with guarded WHERE clause, no key leakage. All tests pass.
**Decision:** Ready to stage files, check for keys, and commit.
