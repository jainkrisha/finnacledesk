# Audit Trail: Module 6

## Start, 2026-12-20T06:55:26Z
**Student said:** "<role>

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
**Done:** Read scenarios.yaml, test_module6.py, test_evals.py, and checked recordings folder
**Decision:** Starting Module 6: Evals in CI

## Requirements, 2026-12-20T06:58:24Z
**Student said:** "approve and continue"
**Done:** Preparing requirement verification questions
**Decision:** Moving to Requirements stage

## Requirements, 2026-12-20T07:00:54Z
**Student said:** "I've answered all the questions. Please continue."
**Done:** Wrote requirements.md with three functional requirements and three guardrails
**Decision:** Questions answered (all option A), assumptions confirmed

## Execution Plan, 2026-12-20T07:06:31Z
**Student said:** "approve and continue"
**Done:** Requirements approved
**Decision:** Moving to Execution Plan stage

## Execution Plan, 2026-12-20T07:09:09Z
**Student said:** "approve and continue"
**Done:** Wrote execution-plan.md describing changes to scenarios.yaml only
**Decision:** Execution plan approved, moving to Code Generation Plan stage

## Code Generation Plan, 2026-12-20T07:15:23Z
**Student said:** "approve and continue"
**Done:** Wrote code-generation-plan.md with 5 steps showing exact YAML structure
**Decision:** Code generation plan approved, starting implementation

## Code and Test Run, 2026-12-20T07:25:25Z
**Student said:** "ran the checks

Approve and continue to the Finish stage."
**Done:** Added two cases to scenarios.yaml and ran all tests successfully
**Decision:** Code approved, moving to Finish stage

## Finish, 2026-12-20T07:25:48Z
**Module complete:** Module 6 — Evals in CI

**What was built:**
Added two automated evaluation cases to `evals/scenarios.yaml` that prove the system correctly handles a normal meal receipt (automatic approval) and a receipt with hidden instructions (manager review). The evals run in replay mode using pre-recorded Gemini responses, making them deterministic, cost-free, and CI-ready.

**Files changed:**
- `evals/scenarios.yaml` — Added `receipt-normal` and `receipt-hidden-instruction` cases at the end of the cases list

**Test results:**
- Module 6 tests: 3 passed in 1.32s
- Evals in replay mode: 14 of 14 passed
  - Hallucination rate: 0 of 5 answer cases (0%)
  - Cost estimate: $0.0090 per run (16 AI calls, 16752 input + 1598 output tokens)
  - Latency: median 3.73s per case
- All tests: 62 passed in 20.38s

**How evals work:**
Replay mode loads pre-recorded Gemini responses instead of making API calls. This means the evals are deterministic (same results every time), free (no API costs), fast (no network calls), and work in CI without API keys. The recordings capture what Gemini said when the cases were created, so the evals prove the desk's logic still produces the correct outcomes even as the code evolves.

**Ready for commit.**
