# Module 3a: Execution Plan

## Files to change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Why this file:** This is the MCP server that exposes tools to the AI model. The module prompt says "Add one tool to `finnacle_mcp_server/server.py`", and the existing `search_handbook` tool shows the pattern to follow.

**Changes:**
- Import `csv` from the standard library (for reading the CSV file)
- Import `Path` from `pathlib` (for constructing the CSV file path)
- Create an empty Pydantic input model `GetMyExpenseClaimsInput` with no fields
- Add the `@mcp.tool()` decorated function `get_my_expense_claims` with:
  - A `ctx: Context` parameter to access the request metadata
  - A docstring describing what the tool returns, the field formats, and that it takes no input
  - Logic to read the asker from `ctx.request_context.meta` using `getattr()`
  - Error handling if no asker is provided
  - Code to open and read `data/expense_claims.csv`
  - Filtering to include only claims where `employee_id` matches the asker
  - Sorting by `expense_date` descending (newest first)
  - Returning the filtered and sorted claims as JSON

## Tests to run

1. **`uv run pytest tests/test_module3a.py`** - Run all locked tests:
   - The tool exists
   - An employee sees only their own claims
   - Claims come newest first
   - Each claim has all required fields
   - The tool takes no inputs
   - A call with no asker is refused
   - An unknown employee gets an empty list

2. **`uv run tools_check.py --as E017`** - Verify E017 sees only their claim (EXP-0033)

3. **`uv run tools_check.py --as E012`** - Verify E012 sees only their claims (EXP-0031 and EXP-0027)

4. **`uv run check.py`** - Verify all existing functionality still works

## What we will NOT do

- **No changes to `mcp_runtime.py`**: It already passes `asker_id` in the request's `_meta`. The module prompt says "You don't need to change it."

- **No changes to `tests/test_module3a.py`**: The module prompt says "They are locked: don't change them."

- **No changes to the CSV files**: They contain the test data we need.

- **No database or caching**: This module reads the CSV directly on each call. A production system would use a database, but that's outside this module's scope.

- **No validation of employee existence**: Per the requirements, an unknown employee ID gets an empty list, not an error.

- **No integration with the chat page yet**: The module prompt says "Until then the chat page can't use this tool, so check it with the commands in the success criteria, not in the chat page." Module 3b will build the agent that decides when to call this tool.

## Unit of work

This is one small unit: add one tool function to one file. The tool follows the existing pattern from `search_handbook`, so it's a straightforward implementation.
