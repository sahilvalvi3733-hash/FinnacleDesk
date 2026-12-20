# Audit Trail - Module 5

## Start, 2026-12-20T10:29:25Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how a person stays in charge of an AI system's decisions, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4, claims that can't be approved automatically are marked for the manager's review. In this module the manager decides them, by opening an Approve or a Reject link and pressing Confirm.

Two things must be true, and both are enforced in code. A link can't be forged or altered: each one carries an HMAC-SHA256 signature made with a secret key that only the desk holds, so changing a single character breaks it. And only the first decision counts: if the manager clicks Approve twice, or Approve and then Reject, the second click changes nothing, even if both arrive at the same moment.

Those two pieces are mine: four functions in `links.py`.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `links.py`: the four empty functions, `sign()`, `make_token()`, `check_token()` and `record_decision()`. Their docstrings are the contract, including the token's exact form.

- `approvals.py`: holds the secret key in `data/approval.key`, stores each link's expiry, and calls your functions. Its commands `uv run approvals.py list` and `uv run approvals.py decide "<link>"` test the links from the terminal.

- `approval_pages.py`: the manager's pages, `/manager` and `/approve`.

- `tests/test_module5.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in the four functions in `links.py`.

</task>

<rules>

- Use Python's `hmac` and `hashlib` modules for the signature, and compare signatures with `hmac.compare_digest`, never `==`, so the time taken doesn't reveal how much of a forged signature was right.

- "First click wins" is one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`; its row count says whether this click was first. Don't read the status first and then write: two clicks at the same moment could both pass the read.

- `record_decision()` doesn't commit; `approvals.py` runs it inside its own transaction.

- Never print, log or commit the key. `data/approval.key` is already in `.gitignore`.

- Change only `links.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module5.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run approvals.py list` shows a waiting claim with an Approve and a Reject link (Sneha's RC-10, filed in Module 4's done checks). If the list is empty because you already decided that claim earlier in this module, don't file anything: quote the output you printed then. Only if no claim has been waiting at any point, file it first: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`.

4. `uv run approvals.py decide "<the Approve link>"` prints "Decision recorded: approved", and running it again prints "Decision already recorded".

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the four functions in `links.py`; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Created guide-state.md and audit.md
**Decision:** Starting Module 5

## Requirements questions answered, 2026-12-20T10:37:07Z
**Student said:** "I've answered all the questions. Please continue."
**Done:** Read answers to all six verification questions
**Decision:** Proceeding to write requirements.md with the specified validation rules

## Requirements approved, 2026-12-20T10:40:42Z
**Student said:** "Approve and continue."
**Done:** Requirements document written and checked against checklist
**Decision:** Moving to Execution Plan stage

## Execution Plan approved, 2026-12-20T10:43:53Z
**Student said:** "Approve and continue."
**Done:** Execution plan written and checked against checklist
**Decision:** Moving to Code Generation Plan stage

## Code Generation Plan approved, 2026-12-20T10:48:39Z
**Student said:** "Approve and continue (when implementing check_token, use `re.fullmatch` with `[0-9]+` instead of `re.match(..., "$")` / `\d+` so trailing newlines or non-ASCII digits are rejected, and guard `if not isinstance(token, str) or not token:` at the start)."
**Done:** Code generation plan written with 15 checkboxed steps
**Decision:** Implementing the four functions in links.py with the specified validation approach

## Code and test run complete, 2026-12-20T11:25:37Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 5: the manager decides\"."
**Done:** Implemented all four functions in links.py and verified with all test suites
**Decision:** Updating guide-state.md and audit.md, then staging and checking for keys before commit

## Finish, 2026-12-20T11:25:37Z
**Student said:** Requesting final verification and commit
**Done:** Module 5 complete - four security-critical functions implemented in links.py:
- sign(): HMAC-SHA256 signature generation (64 hex chars)
- make_token(): Token assembly with cryptographic signature
- check_token(): Multi-layer validation with timing-safe comparison using re.fullmatch() and [0-9]+ patterns
- record_decision(): Race-condition-safe UPDATE with "first click wins" guarantee

All requirements satisfied:
- FR1-FR4: All functional requirements implemented and tested
- G1: Tamper-proof links via HMAC-SHA256 with hmac.compare_digest()
- G2: First decision wins via atomic guarded UPDATE
- G3: Expired links refused via timestamp validation

Test results:
- Module 5 unit tests: 9 passed in 0.06s
- All regression tests: 59 passed in 27.81s
- Integration test: 1 claim waiting with valid links
- End-to-end test: "Decision recorded: approved" then "Decision already recorded"
- Code style check: 9/9 checks passed

**Decision:** Ready for commit
