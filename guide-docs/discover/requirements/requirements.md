# Module 5: Requirements

## Goal

Fill in four functions in `links.py` so the manager can approve or reject claims through signed, time-limited links that work exactly once.

## Functional Requirements

**FR1: Sign a payload with HMAC-SHA256**
`sign(payload, key)` returns the HMAC-SHA256 signature of the payload (UTF-8 encoded) using the secret key, as 64 lowercase hexadecimal characters.

**Test:** Call `sign("EXP-0035.approve.1800172800", KEY)` and verify the result matches the expected hex string from the locked test.

---

**FR2: Create a signed token**
`make_token(claim_id, decision, expires_at, key)` returns a token in the form `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 (from `sign()`) of the first three parts joined by dots.

**Test:** Create a token with `make_token("EXP-0035", "approve", LATER, KEY)` and verify it starts with `"EXP-0035.approve."`, has exactly 3 dots, and passes `check_token()`.

---

**FR3: Validate a token's form, signature and expiry**
`check_token(token, key, now)` returns `(outcome, claim_id, decision)` where:
- `outcome` is `"invalid"` if the token doesn't match the pattern (EXP- followed by 1+ digits, then a dot, then "approve" or "reject", then a dot, then 1-12 digits for the expiry, then a dot, then 64 hex characters for the signature) or if the signature doesn't match (compared with `hmac.compare_digest`)
- `outcome` is `"expired"` if the form and signature are correct but `now >= expires_at`
- `outcome` is `"ok"` if the form, signature and expiry are all valid
- For `"invalid"`, return `""` for both `claim_id` and `decision`; for `"expired"` or `"ok"`, return the parsed values

**Test:** A good token returns `("ok", claim_id, decision)`. Changing any character, using the wrong key, or having `now >= expires_at` returns `"invalid"` or `"expired"` with the correct claim_id and decision. Empty input returns `("invalid", "", "")`.

---

**FR4: Record the manager's decision exactly once**
`record_decision(conn, claim_id, new_status)` updates the claim's status to `new_status` and sets `decided_by` to `"manager"`, but only if the claim's status is currently `"manager_review"`. It returns `True` if a row was changed (this was the first click) or `False` if no row matched (a decision was already recorded, or the claim doesn't exist). The function does not commit; the caller manages the transaction.

**Test:** In a database with one claim at status `"manager_review"`, the first call returns `True` and the status changes to the new value. A second call with a different status returns `False` and the status stays at the first decision's value. A claim not at `"manager_review"` is never changed.

## Guardrails

**G1: Links cannot be forged**
Every token carries an HMAC-SHA256 signature made with a secret key that only the desk holds. Changing even one character anywhere in the token (the claim ID, the decision, the expiry, or the signature itself) breaks the signature, and `check_token()` returns `"invalid"`. The signature comparison uses `hmac.compare_digest()`, not `==`, so the time taken doesn't reveal how much of a forged signature matched.

**Code enforcement:** `check_token()` splits the token, reconstructs the payload (the first three parts joined by dots), calls `sign()` to compute the expected signature, and compares it with the token's signature using `hmac.compare_digest()`.

---

**G2: Only the first decision counts**
If the manager clicks Approve twice, or Approve then Reject, or two people click at the same moment, only the first decision is recorded. No decision is ever overwritten.

**Code enforcement:** `record_decision()` uses one UPDATE with `WHERE claim_id = ? AND status = 'manager_review'`. The database changes the row only if the status is still `"manager_review"`. The function returns the row count: 1 means this was the first click, 0 means someone else already decided. No separate read happens before the write, so two simultaneous clicks can't both pass a "is it still waiting?" check.

---

**G3: The secret key never leaks**
The key in `data/approval.key` is never printed, logged, or committed to version control. It stays inside `approvals.py` and is passed as a parameter to the functions in `links.py`.

**Code enforcement:** `links.py` receives the key as a `bytes` parameter and uses it only for HMAC computation. It doesn't print, log, or store the key. `data/approval.key` is already in `.gitignore`. Before committing, we run `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` to confirm no secrets are staged.

## How Each Requirement Will Be Tested

- **FR1 (sign):** The locked test `test_the_signature_is_hmac_sha256_in_hex()` calls `sign()` with a known payload and key and checks the hex output.
- **FR2 (make_token):** The locked test `test_a_good_link_works()` creates a token and verifies its structure and that it passes validation.
- **FR3 (check_token):** Multiple locked tests check good tokens (`test_a_good_link_works`), altered tokens (`test_a_changed_letter_is_refused`, `test_a_link_signed_with_another_key_is_refused`), badly formed tokens (`test_a_badly_formed_token_is_refused`), and expired tokens (`test_an_expired_link_is_refused`).
- **FR4 (record_decision):** The locked tests `test_the_first_click_records_the_decision`, `test_a_second_click_changes_nothing`, and `test_a_claim_that_is_not_waiting_is_never_changed` create an in-memory database, call `record_decision()` once or twice, and check the return value and the final status.
- **Integration:** After the locked tests pass, we run `uv run approvals.py list` to see a waiting claim with its links, then `uv run approvals.py decide "<link>"` to record a decision and confirm that running it again prints "Decision already recorded".
- **All modules:** `uv run pytest` runs every test from earlier modules to confirm nothing broke.
- **Code quality:** `uv run check.py` checks formatting, imports, and type hints.
