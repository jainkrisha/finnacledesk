# Audit Trail - Module 2

## Start, 2026-12-19T07:08:04Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how retrieval-augmented generation (RAG) works, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Module 1 works: every message reaches `handle(message, asker)` in `handler.py`, which asks Gemini and shows the reply with its token counts.

In this module the desk answers Finance questions from the company's handbook instead of from Gemini's memory. A finance team must be able to check every answer, so the desk finds the handbook rules closest to the question, gives them to Gemini, and shows as sources only the rules that the search really found. A rule ID that Gemini makes up, such as FIN-099, must never appear as a source.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `build_index.py`: downloads the handbook (falling back to the saved copy in `handbook/`), cleans it, embeds each rule with Gemini (one `types.Content` per text) and stores it in Chroma. Only `split_into_rules()` is yours; it uses the given `RULE_ID_PATTERN`.

- `handbook_search.py`: `open_collection()` opens the index, and `embed_question()` turns a question into a vector. `search()` and `found_rule_ids()` are yours.

- `handler.py`: searches the handbook, gives the passages to Gemini, and uses `found_rule_ids()` to decide which rules to show as sources.

- `tests/test_module2.py`: the tests your work must pass. They use the saved handbook, a fake embedder and a throwaway index, so they need no key. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill three functions, as their docstrings describe:

1. `split_into_rules(text)` in `build_index.py`: one passage per rule, with rule_id, title, text and full_content.

2. `search(question)` in `handbook_search.py`: the TOP_K closest passages, best first, each with a score from 0 to 1.

3. `found_rule_ids(reply, passages)` in `handbook_search.py`: the rule IDs the reply names that the search found, in the order the reply first names them.

</task>

<rules>

- A rule's text runs from the end of its heading to the start of the next heading, so no rule swallows the next one.

- The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1.

- `found_rule_ids()` is plain Python: no AI call. An ID the search didn't find is never returned.

- Don't change the given helpers, the download or the embedding, and keep `chromadb` at 1.5.9 as pinned. If you think a version is wrong, check PyPI rather than your memory.

- Keys stay in `.env`; never print them.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module2.py` passes (the live test is skipped).

2. `uv run build_index.py` ends with "Rules indexed: 12".

3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and its citations list only FIN-001 or other rules the reply names.

4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the three functions; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read the project structure, all given files (handler.py, build_index.py, handbook_search.py, tests), the checklist and the steering workflow. Created `guide-docs/guide-state.md` and started the audit trail.
**Decision:** Starting Module 2 from the beginning, following the G.U.I.D.E. classroom workflow.

## Requirements, 2026-12-19T07:12:28Z
**Student said:** "approve and continue"
**Done:** Moving to Requirements stage. Writing requirement verification questions to `guide-docs/discover/requirements/requirement-verification-questions.md`.
**Decision:** Start approved. Moving to Requirements stage.

## Requirements, 2026-12-19T07:22:41Z
**Student said:** "I've answered all the questions and updated the assumptions. Please continue."
**Done:** Read the answers. Writing requirements document to `guide-docs/discover/requirements/requirements.md`.
**Decision:** Approved: skip preamble text, clamp scores to [0,1], deduplicate IDs preserving first occurrence, use case-sensitive matching, include empty rule text, use valid rule headings as boundaries. Dynamic extraction, no hardcoded counts.

## Execution Plan, 2026-12-19T07:28:15Z
**Student said:** "Approve and continue.

One minor implementation clarification: in search(), call the existing open_collection() helper before embed_question(question), so a missing handbook index raises the expected FileNotFoundError immediately without making an unnecessary Gemini API call.

Preserve all other approved requirements."
**Done:** Requirements approved. Writing execution plan to `guide-docs/discover/plans/execution-plan.md`. Noted: call open_collection() before embed_question() to fail fast on missing index.
**Decision:** Requirements approved. Moving to Execution plan stage. Search will check for index before making API call.

## Code Generation Plan, 2026-12-19T07:32:08Z
**Student said:** "approve and continue"
**Done:** Execution plan approved. Writing code generation plan to `guide-docs/build/plans/code-generation-plan.md`.
**Decision:** Execution plan approved. Moving to Code generation plan stage.

## Code and Test Run, 2026-12-19T07:35:17Z
**Student said:** "approve and continue"
**Done:** Code generation plan approved. Implementing the three functions: split_into_rules() in build_index.py, search() and found_rule_ids() in handbook_search.py.
**Decision:** Code generation plan approved. Moving to implementation.

## Code and Test Run, 2026-12-19T07:48:23Z
**Student said:** "approve and continue"
**Done:** Implementation complete. All automated tests passed: 6 unit tests, build_index completed with 12 rules, meal question cites FIN-001, FIN-099 question shows no citations, all 8 system checks passed. Writing Finish entry.
**Decision:** Code and test run approved. Moving to Finish stage.

## Finish, 2026-12-19T07:52:41Z
**Done:** Module 2 implementation complete. Implemented split_into_rules() (parsing 12 rules with boundaries), search() (embedding + Chroma query with scored passages), and found_rule_ids() (filtering citations to verified sources only). All tests pass. Updated guide-state.md. Ready for key check and commit.
**Decision:** Module 2 complete and verified. Implementation meets all requirements and passes all tests. Code preserved all existing imports, helpers, constants, and tests.

## Finish, 2026-12-19T07:57:28Z
**Student said:** "Please commit with the message "Module 2: answers from the handbook". Ensure guide-docs/audit.md and guide-state.md are fully updated and committed, leaving the working tree clean."
**Done:** Staged 9 files (build_index.py, handbook_search.py, and all guide-docs). Ran key check - no API keys found in staged files. Committed with message "Module 2: answers from the handbook". Working directory is clean.
**Decision:** Module 2 committed successfully as 7f75f68. Implementation complete.
