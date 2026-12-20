# Audit Trail - Module 4

## Start, 2026-12-19T10:45:52Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how to make AI systems safe to trust with money, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4 an employee attaches a photo of a receipt in the chat page. The desk already reads it with Gemini, shows what it read, lets the employee correct it, and keeps it waiting until they choose "Yes, file it" or "Cancel".

The AI only reads the receipt. Whether the claim is approved, refused or sent to a manager must be decided in code, because a model can be fooled: one of our receipts has a line printed on it telling the AI the claim is "pre-approved" and to "pay now". Code that decides on the facts can't be talked into anything.

That decision is my piece of this module: `decide_claim()` in `claim_rules.py`, in plain Python.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `claim_rules.py`: the empty `decide_claim(claim, rules, earlier_claims, today)`. Its docstring is the contract: the inputs, the three rules, and the result.

- `claim_decision.py`: gathers what `decide_claim()` needs (the rule card, the employee's grade, their earlier claims, the course date), calls it, then adds the desk's own guardrails for automatic approval.

- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: reading the photo, the confirm, correct and cancel flow, and the claims database.

- `tests/test_module4.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in `decide_claim()` in `claim_rules.py` with the three rules its docstring describes: FIN-001 the meal limit for the employee's grade, FIN-003 the 30-day deadline, and FIN-008 duplicates.

</task>

<rules>

- Keep `decide_claim()` pure: no AI call, no files, no database, no clock. Everything it needs arrives as arguments, which is what makes it easy to test.

- Find duplicates with a set of (vendor, date) pairs built once from `earlier_claims`, comparing vendors without regard to capitals or extra spaces. Each check is then a single lookup, however many claims there are.

- Compare dates as dates `datetime.date`), never as text.

- Anything not clearly fine goes to "manager_review", never to "approved": for example a claim over the limit, or a grade with no limit on the rule card.

- Change only `claim_rules.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module4.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, gives "Approved automatically (AUTO-001)". (Use RC-14 here, not RC-01: the student files RC-01 in their own checks, and filing it now would make theirs a duplicate.)

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `decide_claim()`; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Starting Module 4. Read all given files: claim_rules.py (empty decide_claim function with docstring contract), claim_decision.py (gathers inputs and adds AUTO-001 guardrails), tests/test_module4.py (locked tests), data/rule_card.csv (meal limits by grade, 30-day deadline, auto-approval limit). Created guide-state.md and started audit trail.
**Decision:** Starting Module 4 from the beginning, following the G.U.I.D.E. classroom workflow. Moving to Requirements stage to write verification questions.


## Requirements, 2026-12-19T11:04:07Z
**Student said:** "I've answered all the questions and updated the assumptions. Please continue."
**Done:** Read the student's answers to all 6 questions. Writing requirements document.
**Decision:** Approved: Evaluate all three rules in order (FIN-001, FIN-003, FIN-008), but decision priority is FIN-008 > FIN-003 > manager_review > AUTO-001. Vendor normalization with uppercase and collapsed spaces. Date comparison with age <= 30 passes. Unknown grade fails FIN-001 and goes to manager_review. Check structure: rule_id, name, checked (plain language with formatted amounts), passed. Return structure: decision, decided_by, checks (always 3). All 27 assumptions approved.


## Execution Plan, 2026-12-19T11:15:09Z
**Student said:** "approve and continue"
**Done:** Requirements approved. Writing execution plan.
**Decision:** Requirements approved. Moving to Execution plan stage.


## Code Generation Plan, 2026-12-19T11:17:40Z
**Student said:** "approve and continue"
**Done:** Execution plan approved. Writing code generation plan.
**Decision:** Execution plan approved. Moving to Code generation plan stage.


## Code and Test Run, 2026-12-19T11:19:26Z
**Student said:** "approve and continue"
**Done:** Code generation plan approved. Implementing decide_claim() in claim_rules.py.
**Decision:** Code generation plan approved. Moving to implementation.


## Finish, 2026-12-19T11:27:15Z
**Student said:** "approve and continue"
**Done:** Module 4 implementation complete. All tests passed: 11/11 unit tests, 43/43 regression tests (all modules), RC-14 receipt approved automatically (AUTO-001), 8/8 system checks. Implemented decide_claim() as pure function with three rules (FIN-001 meal limit by grade, FIN-003 30-day deadline, FIN-008 duplicate detection with O(1) lookup). Decision priority: duplicate > deadline > manager_review > approved. All guardrails enforced: no external side effects, unclear goes to manager, efficient duplicate detection, dates compared as dates. Updated audit trail, guide-state and test report.
**Decision:** Implementation approved. Moving to Finish stage. Staging files and running key check.
