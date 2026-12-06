# Module 3a Audit Trail

## Start, 2026-12-06T10:53:36Z
**Student said:** 
```
<session_context>
Only the last <session_context> block is current; it remains current until a later block supersedes it.
The current model is Claude Sonnet 4.5.
</session_context>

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
**Done:** Read the existing code and created guide-state.md
**Decision:** Starting Module 3a, moving to Requirements stage

## Start approval, 2026-12-06T10:54:58Z
**Student said:** "approve and continue"
**Done:** Starting Requirements stage
**Decision:** Approved to proceed to Requirements

## Requirements questions answered, 2026-12-06T11:04:01Z
**Student said:** "I've answered all the questions and approve the assumptions (just make sure the CSV is read on every call). Please continue."
**Done:** Read answers from requirement-verification-questions.md
**Decision:** Answers confirmed: return all CSV fields including decided_by, amounts as numbers in rupees, read CSV on every call, no input parameters

## Requirements approval, 2026-12-06T11:08:07Z
**Student said:** "approve and continue"
**Done:** Wrote requirements.md with 4 functional requirements and 3 guardrails, verified against checklist
**Decision:** Requirements approved, moving to Execution Plan

## Execution plan approval, 2026-12-06T11:11:18Z
**Student said:** "approve and continue"
**Done:** Wrote execution-plan.md showing only server.py changes, tests to run, and what we won't do
**Decision:** Execution plan approved, moving to Code Generation Plan

## Code generation plan approval, 2026-12-06T11:15:07Z
**Student said:** "Approve and continue"
**Done:** Wrote code-generation-plan.md with 15 checkboxed steps
**Decision:** Code generation plan approved, starting implementation

## Code and test run complete, 2026-12-06T11:24:14Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 3a: the claims tool\"."
**Done:** Implemented get_my_expense_claims tool, all tests pass (7 pytest, tools_check for E017 and E012, check.py 8/8)
**Decision:** Moving to Finish stage

## Finish, 2026-12-06T11:24:14Z
**What was built:** One MCP tool, `get_my_expense_claims`, added to `finnacle_mcp_server/server.py`. The tool reads `data/expense_claims.csv` fresh on every call, returns only the asker's claims sorted newest first, and accepts zero inputs so the AI model cannot request another employee's data. The asker is read from `ctx.request_context.meta.asker_id`, never from the model's arguments.
**Tests passed:** `uv run pytest tests/test_module3a.py` (7 passed), `uv run tools_check.py --as E017` (1 claim: EXP-0033), `uv run tools_check.py --as E012` (2 claims: EXP-0031, EXP-0027), `uv run check.py` (8/8 checks passed).
**Security enforced:** An employee sees only their own claims. The tool has no input parameters, reads the asker from system metadata, and fails with "Missing asker_id in request metadata" if no asker is provided.
**Files changed:** `finnacle_mcp_server/server.py` (added imports for csv and Path, added GetMyExpenseClaimsInput Pydantic model, added get_my_expense_claims tool function).
**Documents created:** `guide-docs/guide-state.md`, `guide-docs/audit.md`, `guide-docs/discover/requirements/requirement-verification-questions.md`, `guide-docs/discover/requirements/requirements.md`, `guide-docs/discover/plans/execution-plan.md`, `guide-docs/build/plans/code-generation-plan.md`.
**Ready for commit:** Proceeding with key check and staging.
