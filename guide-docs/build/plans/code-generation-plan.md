# Module 3a: Code Generation Plan

## Steps

- [x] **Step 1:** Add imports to `finnacle_mcp_server/server.py`
  - Import `csv` from the standard library
  - Import `Path` from `pathlib`

- [x] **Step 2:** Create the empty Pydantic input model
  - Define `GetMyExpenseClaimsInput` class inheriting from `BaseModel`
  - Add a docstring: "The checked input of get_my_expense_claims (no fields)."
  - Leave the class body empty (using `pass`) to enforce zero inputs

- [x] **Step 3:** Write the tool function signature and decorator
  - Add `@mcp.tool()` decorator
  - Define `get_my_expense_claims(ctx: Context) -> str:`
  - The function takes only `ctx`, no other parameters

- [x] **Step 4:** Write the tool's docstring for the AI model
  - State: "Get the expense claims of the employee who is asking"
  - List the nine fields returned and their formats:
    - claim_id (string, e.g. EXP-0033)
    - employee_id (string, e.g. E017)
    - expense_date (YYYY-MM-DD)
    - vendor (string)
    - category (string)
    - amount (number in rupees)
    - status (string, e.g. pending or approved)
    - decided_by (string, empty for pending claims)
    - submitted_on (YYYY-MM-DD)
  - State: "Returns a JSON list, newest expense first"
  - State: "Takes no input"

- [x] **Step 5:** Read the asker from request metadata
  - Call `asker_id_from(ctx)` to get the asker (using the existing helper function)
  - Log with `logger.info("get_my_expense_claims called by %s", asker_id)`

- [x] **Step 6:** Handle missing asker
  - Check if `asker_id` is `None`
  - If `None`, raise `ValueError("Missing asker_id in request metadata")`

- [x] **Step 7:** Read and parse the CSV file
  - Construct the path: `claims_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
  - Open the file with UTF-8 encoding: `with open(claims_path, encoding="utf-8") as f:`
  - Create a CSV DictReader: `reader = csv.DictReader(f)`
  - Read all rows into a list: `all_claims = list(reader)`

- [x] **Step 8:** Filter claims for the asker
  - Filter `all_claims` to include only rows where `row["employee_id"] == asker_id`
  - Store result in `my_claims`

- [x] **Step 9:** Convert amount to integer
  - For each claim in `my_claims`, convert `claim["amount"]` from string to `int`
  - This ensures amounts are JSON numbers, not strings

- [x] **Step 10:** Sort claims newest first
  - Sort `my_claims` by `expense_date` in descending order
  - Use `sorted(my_claims, key=lambda c: c["expense_date"], reverse=True)`

- [x] **Step 11:** Return as JSON
  - Return `json.dumps(my_claims, ensure_ascii=False)`

- [x] **Step 12:** Run the locked tests
  - Execute `uv run pytest tests/test_module3a.py`
  - Verify all 7 tests pass

- [x] **Step 13:** Run tools_check for E017
  - Execute `uv run tools_check.py --as E017`
  - Verify it lists only EXP-0033

- [x] **Step 14:** Run tools_check for E012
  - Execute `uv run tools_check.py --as E012`
  - Verify it lists EXP-0031 and EXP-0027 in that order

- [x] **Step 15:** Run check.py
  - Execute `uv run check.py`
  - Verify all checks pass
