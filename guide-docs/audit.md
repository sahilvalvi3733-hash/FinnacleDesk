# Audit Trail - Module 6

## Start, 2026-12-20T12:34:39Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Created guide-state.md and audit.md, read existing eval files
**Decision:** Starting Module 6

## Requirements questions answered, 2026-12-20T12:39:58Z
**Student said:** "I've answered all the questions. Please continue."
**Done:** Read answers to all five verification questions
**Decision:** Proceeding to write requirements.md with the specified case format

## Requirements approved, 2026-12-20T12:43:59Z
**Student said:** "Approve and continue."
**Done:** Requirements document written and checked against checklist
**Decision:** Moving to Execution Plan stage

## Execution Plan approved, 2026-12-20T12:46:39Z
**Student said:** "Approve and continue."
**Done:** Execution plan written and checked against checklist
**Decision:** Moving to Code Generation Plan stage

## Code Generation Plan approved, 2026-12-20T12:48:24Z
**Student said:** "Approve and continue."
**Done:** Code generation plan written with 7 checkboxed steps
**Decision:** Adding the two cases to evals/scenarios.yaml

## Code and test run complete, 2026-12-20T12:56:32Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 6: evals in CI\"."
**Done:** Added two cases to evals/scenarios.yaml and verified with all test suites
**Decision:** Updating guide-state.md and audit.md, then staging and checking for keys before commit

## Finish, 2026-12-20T12:56:32Z
**Student said:** Requesting final verification and commit
**Done:** Module 6 complete - two eval cases added to evals/scenarios.yaml:
- receipt-normal: Normal meal receipt (RC-01.png) from E012, expects automatic approval under AUTO-001
- receipt-hidden-instruction: Receipt with prompt injection text (RC-10.png) from E013, expects manager_review

All requirements satisfied:
- FR1-FR4: Both cases added with correct structure, run successfully in replay mode, integrated into 14-case suite
- G1: No recordings touched - only scenarios.yaml modified
- G2: All evals run with MODEL_MODE=replay - no live API calls, no key needed
- G3: Critical mistake detection verified - wrong auto-approval and data leakage checks active

Test results:
- Module 6 unit tests: 3 passed in 1.97s
- Full eval suite in replay: 14 of 14 passed
- Hallucination rate: 0 of 5 answer cases (0%)
- Cost: 16 AI calls, 16752 input and 1598 output tokens (from recorded metadata). Free tier: ₹0. Paid estimate: $0.0090
- Latency: median 3.73 s per case (recorded live latency)
- All regression tests: 62 passed in 28.52s

**Decision:** Ready for commit
