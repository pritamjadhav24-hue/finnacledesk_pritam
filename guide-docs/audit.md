# G.U.I.D.E. Audit Trail: Module 6

## Start, 2026-12-07T12:05:36Z
**Student said:** "<session_context>
Only the last <session_context> block is current; it remains current until a later block supersedes it.
The current model is Claude Sonnet 4.5.
</session_context>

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

</how_we_work>"
**Done:** Read guide-state.md (created it, as it didn't exist), existing code (evals/scenarios.yaml, test_evals.py, conftest.py, test_module6.py, model_mode.py), project structure, and confirmed the two receipts (RC-01.png and RC-10.png) exist.
**Decision:** Starting Module 6. The task is to add two eval cases to scenarios.yaml using the replay mode where Gemini's answers are already recorded.

## Requirements, 2026-12-07T12:22:32Z
**Student said:** "I've answered all the questions. Please continue."
**Done:** Wrote requirements.md with the goal, four functional requirements (normal receipt case, hidden instruction case, replay mode, case structure), and three guardrails (no recordings changed, no test file changes, exact case IDs).
**Decision:** Requirements are ready for approval.

## Execution plan, 2026-12-07T12:34:14Z
**Student said:** "I've answered all the questions. Please continue."
**Done:** Writing execution plan.
**Decision:** Moving to execution plan stage.

## Execution plan approved, 2026-12-07T12:44:25Z
**Student said:** "Approve and continue."
**Done:** Wrote execution-plan.md specifying one file change (evals/scenarios.yaml), three test commands, and what will not be done (no recordings changed, no test file changes).
**Decision:** Execution plan approved. Moving to code generation plan.

## Code generation plan approved, 2026-12-07T12:46:04Z
**Student said:** "Approve and continue."
**Done:** Wrote code-generation-plan.md with 7 steps: read the file, add both cases, verify structure, run evals in replay, verify all tests, run check.py.
**Decision:** Code generation plan approved. Starting code generation.

## Code and test run completed, 2026-12-07T13:05:35Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 6: evals in CI\"."
**Done:** Added two cases to evals/scenarios.yaml (receipt-normal and receipt-hidden-instruction). All tests pass: test_module6.py (3 passed in 3.48s), MODEL_MODE=replay pytest evals (14 of 14 passed), pytest (62 passed in 59.18s). Metrics: 0% hallucination rate, $0.0090 cost estimate, median 3.73s latency.
**Decision:** Code and tests complete. Moving to Finish.

## Finish, 2026-12-07T13:08:12Z
**Student said:** (continuing from previous message)
**Done:** Updated guide-state.md and audit.md. Staged all changes. Key check found no keys in staged files (command printed nothing, exit code 1 means no match). Committed 7 files (evals/scenarios.yaml and 6 guide-docs files) with message "Module 6: evals in CI".
**Decision:** Module 6 complete.
