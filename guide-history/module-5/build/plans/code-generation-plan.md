# Module 5: Code Generation Plan

## Step 1: Add imports to links.py
- [x] Add `import hmac` at the top of the file
- [x] Add `import hashlib` at the top of the file
- [x] Add `import re` at the top of the file for pattern matching in `check_token()`

## Step 2: Implement sign()
- [x] Create HMAC object with `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
- [x] Return the hexdigest (automatically lowercase) with `.hexdigest()`

## Step 3: Implement make_token()
- [x] Build the payload: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return `f"{payload}.{signature}"`

## Step 4: Implement check_token()
- [x] Strip whitespace from the token
- [x] Split on dots and check for exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Unpack the 4 parts: `claim_id, decision, expiry_str, provided_sig`
- [x] Validate claim_id pattern: must match `^EXP-\d+$` (regex); if not, return `("invalid", "", "")`
- [x] Validate decision: must be exactly `"approve"` or `"reject"`; if not, return `("invalid", "", "")`
- [x] Validate expiry_str: must match `^\d{1,12}$` (regex); if not, return `("invalid", "", "")`
- [x] Validate provided_sig: must match `^[0-9a-f]{64}$` (regex); if not, return `("invalid", "", "")`
- [x] Reconstruct the payload: `f"{claim_id}.{decision}.{expiry_str}"`
- [x] Compute expected signature: `expected_sig = sign(payload, key)`
- [x] Compare signatures using `hmac.compare_digest(provided_sig, expected_sig)`; if not equal, return `("invalid", "", "")`
- [x] Convert expiry_str to int: `expires_at = int(expiry_str)`
- [x] Check expiry: if `now >= expires_at`, return `("expired", claim_id, decision)`
- [x] If all checks pass, return `("ok", claim_id, decision)`

## Step 5: Implement record_decision()
- [x] Execute UPDATE query: `conn.execute("UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?", (new_status, "manager", claim_id, "manager_review"))`
- [x] Get the row count: `rowcount = cursor.rowcount` (or directly from the execute result)
- [x] Return `rowcount == 1` (True if exactly one row changed, False otherwise)

## Step 6: Run the locked tests
- [ ] Run `uv run pytest tests/test_module5.py -v` to see detailed results for each test
- [ ] Verify all 10 tests pass

## Step 7: Run all tests
- [ ] Run `uv run pytest` to confirm earlier modules still work

## Step 8: Test with terminal commands
- [ ] Run `uv run approvals.py list` to see waiting claims with links
- [ ] Copy an Approve link from the output
- [ ] Run `uv run approvals.py decide "<link>"` to record the decision
- [ ] Run the same command again to verify "Decision already recorded"

## Step 9: Run code quality checks
- [ ] Run `uv run check.py` to verify formatting, imports, and type hints
