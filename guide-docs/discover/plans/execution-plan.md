# Module 5: Execution Plan

## Files to Change

**Only one file changes:**

1. **`links.py`** - Fill in the four empty functions:
   - `sign(payload, key)` - 3 lines: import hmac and hashlib at the top of the file, compute HMAC-SHA256, return as hex
   - `make_token(claim_id, decision, expires_at, key)` - 2 lines: build payload from first three parts, return payload + signature
   - `check_token(token, key, now)` - 15-20 lines: parse token (split on dots), validate structure (4 parts, pattern matching for claim ID/decision/expiry/signature), verify signature with `hmac.compare_digest`, check expiry, return appropriate tuple
   - `record_decision(conn, claim_id, new_status)` - 3 lines: execute UPDATE with WHERE clause, check row count, return boolean

## Tests to Run

After implementing the functions:

1. **`uv run pytest tests/test_module5.py`** - All 10 locked tests for the four functions must pass
2. **`uv run pytest`** - All tests from earlier modules must still pass
3. **`uv run approvals.py list`** - See a waiting claim with Approve and Reject links (RC-10 from Module 4, or file it first if none exists)
4. **`uv run approvals.py decide "<approve link>"`** - Decision recorded, then decision already recorded on second run
5. **`uv run check.py`** - All formatting and type checks pass

## What We Will Not Do

- Not changing any other files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py` are locked and given)
- Not adding extra tests (the locked tests are complete)
- Not adding logging or error messages beyond what the function signatures require
- Not modifying how the secret key is stored or loaded (that's in `approvals.py`)
- Not building web UI changes (the pages are already complete in `approval_pages.py`)
