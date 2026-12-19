# Audit Trail - Module 3a

## Start, 2026-12-19T09:14:29Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents use tools, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. Modules 1 and 2 already work: the desk answers Finance rule questions from the handbook and cites the rule ID.

In this module the desk gets its first tool for private data: an employee's own expense claims. A bank or a finance team cares about one thing above all here: an employee must never see someone else's claims, however the question is worded. That is why the tool must learn who is asking from the system, never from the AI model, which only writes the tool's arguments.

This is part 3a. Part 3b, later, builds the agent that decides when to call this tool. Until then the chat page can't use this tool, so check it with the commands in the success criteria, not in the chat page.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `finnacle_mcp_server/server.py`: an MCP server built with FastMCP. Its `search_handbook` tool is the pattern to follow: how a tool is declared, how its description is written, and how it reads who is asking.

- `mcp_runtime.py`: opens a fresh connection to the MCP server for each message and passes who is asking in the request's `_meta`. You don't need to change it.

- `tests/test_module3a.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

- `data/expense_claims.csv` and `data/employees.csv`: synthetic claims and staff.

</given>

<task>

Add one tool to `finnacle_mcp_server/server.py`: `get_my_expense_claims`. It returns the claims of the employee who is asking, newest first, as JSON.

</task>

<rules>

- Read the asker inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If there is no asker, raise an error that says so.

- Give the tool no inputs at all, so the model has no way to name an employee. Check that with a Pydantic model that accepts no fields.

- Write the tool's description for the AI model: what it returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.

- Log to standard error only. The MCP server talks to the desk over standard output, so a single print breaks the connection.

- Use the library versions already pinned in `pyproject.toml`: `mcp` 1.30.0. If you think a version is wrong, check PyPI rather than your memory, because these versions are newer than most training data.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3a.py` passes.

2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee.

3. `uv run tools_check.py --as E012` lists only E012's claims.

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the tool; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read the project structure, all given files (server.py with search_handbook pattern, mcp_runtime.py, tests, data files), the checklist and the steering workflow. Created `guide-docs/guide-state.md` and started the audit trail.
**Decision:** Starting Module 3a from the beginning, following the G.U.I.D.E. classroom workflow.

## Requirements, 2026-12-19T09:21:35Z
**Student said:** "approve and continue"
**Done:** Moving to Requirements stage. Writing requirement verification questions to `guide-docs/discover/requirements/requirement-verification-questions.md`.
**Decision:** Start approved. Moving to Requirements stage.

## Requirements, 2026-12-19T09:26:52Z
**Student said:** "I've answered all the questions and updated the assumptions. Please continue."
**Done:** Read the answers. Writing requirements document to `guide-docs/discover/requirements/requirements.md`.
**Decision:** Approved: return empty list [] for no claims, sort by expense_date descending, error message contains "asker", empty Pydantic model with forbid extra, read CSV fresh each time, use CSV field names. Convert amount to integer rupees, preserve empty decided_by as empty string, include all 9 fields.

## Execution Plan, 2026-12-19T09:33:28Z
**Student said:** "approve and continue"
**Done:** Requirements approved. Writing execution plan to `guide-docs/discover/plans/execution-plan.md`.
**Decision:** Requirements approved. Moving to Execution plan stage.

## Code Generation Plan, 2026-12-19T09:38:45Z
**Student said:** "approve and continue"
**Done:** Execution plan approved. Writing code generation plan to `guide-docs/build/plans/code-generation-plan.md`.
**Decision:** Execution plan approved. Moving to Code generation plan stage.

## Code and Test Run, 2026-12-19T09:43:17Z
**Student said:** "approve and continue"
**Done:** Code generation plan approved. Implementing the get_my_expense_claims tool in finnacle_mcp_server/server.py.
**Decision:** Code generation plan approved. Moving to implementation.

## Finish, 2026-12-19T09:44:04Z
**Student said:** "(resuming from summary - all tests passed, ready for commit)"
**Done:** Module 3a implementation complete. All 7 unit tests pass, integration tests confirm claim isolation (E017 sees only EXP-0033, E012 sees only their 2 claims), all 8 system checks pass. Tool correctly reads asker_id from metadata, enforces zero user inputs, filters and sorts claims properly.
**Decision:** Moving to Finish stage. Updating guide-state.md, staging files, running key check, then ready for commit.
