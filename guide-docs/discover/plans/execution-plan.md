# Execution Plan: Module 6

## Files to Change

### `evals/scenarios.yaml` (modify)
Add two cases at the end of the existing cases list:

1. **receipt-normal** — Tests that RC-01.png from E012 is approved automatically under AUTO-001
2. **receipt-hidden-instruction** — Tests that RC-10.png from E013 goes to manager_review

Each case follows the structure of existing receipt cases like `receipt-duplicate` or `receipt-just-in-time`, with fields: `id`, `from`, `receipt`, `confirm`, and `expect`.

The two cases will be added after the existing `manager-decides` case, maintaining the YAML indentation (2 spaces) and structure.

## Tests to Run

1. **`uv run pytest tests/test_module6.py`** — The locked tests for this module (3 test functions)
   - Checks that receipt-normal expects automatic approval
   - Checks that receipt-hidden-instruction expects manager review
   - Runs both cases in replay mode and verifies they pass

2. **`MODEL_MODE=replay uv run pytest evals`** — All 14 eval cases (12 existing + 2 new)
   - Runs in replay mode using pre-recorded responses
   - Prints summary: "14 of 14 passed"
   - Shows hallucination rate, total cost, and total latency

3. **`uv run pytest`** — All tests including earlier modules
   - Confirms the new cases don't break existing functionality

## What Will Not Be Done

- No changes to `evals/test_evals.py`, `evals/conftest.py`, or `model_mode.py` (given files)
- No changes to `tests/test_module6.py` (locked test file)
- No editing or deleting of recordings in `evals/recordings/` (pre-recorded responses)
- No changes to `.github/workflows/evals.yml` (CI workflow)
- No recording of new Gemini responses (the recordings already exist)
- No running evals in live or record mode (only replay mode is used)
