# Module 3a: Requirements

## Goal
Add the `get_my_expense_claims` MCP tool so an AI agent can retrieve an employee's expense claims from private data. The tool enforces the critical security rule: an employee sees only their own claims, never another employee's data.

## Functional Requirements

### FR1: Return the asker's claims only
The tool returns all expense claims where `employee_id` matches the asker, sorted newest first by `expense_date`. An employee with no claims gets an empty list. An unknown employee ID (like E999) also gets an empty list, not an error.

**Test:** `uv run pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims` passes, showing E017 sees only EXP-0033.

### FR2: Include all CSV fields
Each claim in the JSON response has these nine fields from `data/expense_claims.csv`: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, and `submitted_on`. Dates stay as YYYY-MM-DD strings. Amounts are whole numbers (no rupee symbol). An empty `decided_by` field (for pending claims) stays empty.

**Test:** `uv run pytest tests/test_module3a.py::test_each_claim_has_the_described_fields` passes, confirming all fields are present.

### FR3: Sort newest first
Claims are sorted by `expense_date` descending, so the most recent expense appears first in the list.

**Test:** `uv run pytest tests/test_module3a.py::test_claims_come_newest_first` passes, showing E012's claims ordered as EXP-0031 (2026-12-02) before EXP-0027 (2026-11-20).

### FR4: Read the CSV on every call
The tool opens and reads `data/expense_claims.csv` fresh on each call, so it always returns current data.

**Test:** No automated test for this (a test would need to modify the CSV between calls), but the implementation will show the file is opened inside the tool function.

## Guardrails

### GR1: Who is asking comes from the system, never from the model
The tool accepts zero input parameters. The asker's employee ID is read from `ctx.request_context.meta.asker_id`, which the desk's `mcp_runtime.py` sets. The AI model writes the tool's arguments, so giving it no way to name an employee means it cannot ask for someone else's data, however the user phrases the question.

**How code enforces it:** 
- The tool's Pydantic input model has no fields.
- The tool reads `asker_id` with `getattr(ctx.request_context.meta, "asker_id", None)`.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` passes, verifying the tool's input schema has no properties.

### GR2: A call with no asker fails immediately
If `asker_id` is missing from `_meta`, the tool raises an error with a message containing the word "asker". This prevents the tool from accidentally returning all claims or returning nothing silently when the caller forgets to identify the user.

**How code enforces it:**
- After reading `asker_id` from meta, check if it is `None`.
- If `None`, raise a `ValueError` with the message "Missing asker_id in request metadata".

**Test:** `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` passes, confirming the tool returns an error and the message includes "asker".

### GR3: Log only to stderr
The MCP server communicates over stdout using JSON-RPC. Any output to stdout breaks the protocol. All logging goes to stderr using the `logger` already configured in the module.

**How code enforces it:**
- Use `logger.info()` or `logger.error()` for any diagnostic output.
- Never use `print()`.

**Test:** `uv run pytest tests/test_module3a.py` runs without JSON-RPC errors.

## Success Criteria
The module is done when:
1. `uv run pytest tests/test_module3a.py` passes every test.
2. `uv run tools_check.py --as E017` lists EXP-0033 and no other employee's claims.
3. `uv run tools_check.py --as E012` lists only E012's claims (EXP-0031 and EXP-0027).
4. `uv run check.py` passes every line.
