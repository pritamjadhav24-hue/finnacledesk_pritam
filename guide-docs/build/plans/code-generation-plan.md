# Code generation plan: Module 4

## Steps

- [x] **Step 1:** Parse the expense_date string to a `datetime.date` object using `date.fromisoformat()`.

- [x] **Step 2:** Build a set of (normalized_vendor, date_string) pairs from `earlier_claims`. Normalize each vendor by converting to uppercase and collapsing whitespace: `" ".join(vendor.split()).upper()`.

- [x] **Step 3:** Check FIN-001 meal limit. Get the limit for the claim's grade from `rules["meal_limit"]`. If the grade is not in the dictionary or is empty, the check fails. If the amount is at or under the limit, the check passes. Record the check with rule_id "FIN-001", name "Meal limit for grade", checked showing the amount and limit with ₹ and commas, and passed True/False.

- [x] **Step 4:** Check FIN-003 deadline. Calculate the age in days as `(today - expense_date).days`. If age is at most `rules["max_age_days"]`, the check passes. Record the check with rule_id "FIN-003", name "Claim filed within 30 days", checked showing the expense date and age in days, and passed True/False.

- [x] **Step 5:** Check FIN-008 duplicate. Normalize the claim's vendor the same way as in step 2. Look up `(normalized_vendor, expense_date_string)` in the set. If found, the check fails (it's a duplicate). Record the check with rule_id "FIN-008", name "Not a duplicate", checked showing the vendor and date, and passed True/False.

- [x] **Step 6:** Decide the outcome. If FIN-008 failed (duplicate), return `{"decision": "refused", "decided_by": "FIN-008", "checks": [...]}`. If FIN-003 failed but FIN-008 passed, return `{"decision": "refused", "decided_by": "FIN-003", "checks": [...]}`. If FIN-001 failed but FIN-003 and FIN-008 passed, return `{"decision": "manager_review", "decided_by": "", "checks": [...]}`. If all three passed, return `{"decision": "approved", "decided_by": "AUTO-001", "checks": [...]}`.

- [x] **Step 7:** Run `uv run pytest tests/test_module4.py` to verify all eleven locked tests pass.

- [x] **Step 8:** Run `uv run pytest` to verify all earlier module tests still pass.

- [x] **Step 9:** Run the integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, and verify the response includes "Approved automatically (AUTO-001)".

- [x] **Step 10:** Run `uv run check.py` and verify every line passes.
