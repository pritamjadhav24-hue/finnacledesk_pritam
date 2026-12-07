# Execution plan: Module 4

## Files to change

### 1. `claim_rules.py`

**What:** Fill in the `decide_claim()` function body (currently raises `NotImplementedError`).

**Why:** This is the only file I will change. The function implements the three business rules.

**How:**
1. Parse the expense_date from string to `datetime.date`
2. Build a set of (normalized_vendor, date) pairs from `earlier_claims` for fast duplicate lookup
3. Check FIN-001: amount at or under the meal limit for the grade
4. Check FIN-003: expense age at most 30 days
5. Check FIN-008: not a duplicate
6. Return the decision based on which checks passed

## Tests to run

### Unit tests
- `uv run pytest tests/test_module4.py` — the eleven locked tests for `decide_claim()`
- `uv run pytest` — all tests including earlier modules

### Integration test
- `uv run ask.py --receipt receipts/RC-14.png --as E012` — read the receipt
- `uv run ask.py "Yes, file it" --as E012` — file the claim and check for "Approved automatically (AUTO-001)"

### Code quality
- `uv run check.py` — linter, type hints, style

## What I will not do

- Change the given files (`claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, `tests/test_module4.py`)
- Add imports beyond `datetime.date` (already imported in the file)
- Add any AI call, file access, database query, or clock read inside `decide_claim()`
- Add configuration or rule changes (the rule card in `data/rule_card.csv` is given)

## Work estimate

One unit of work: fill in one function body with about 40–50 lines of Python.
