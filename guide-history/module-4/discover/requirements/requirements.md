# Requirements: Module 4 claim decision

## Goal

Implement `decide_claim()` in `claim_rules.py` to approve, refuse or escalate an expense claim with three business rules in plain Python. The function is pure (no AI call, no files, no database, no clock) so it is easy to test and cannot be fooled by text on a receipt.

## Functional requirements

### FR-1: Check the meal limit (FIN-001)

The claim's amount must be at or under the meal limit for the employee's grade. The rule card defines limits for grades 1, 2, and 3. A claim exactly at the limit passes. A claim one rupee over the limit, or a grade with no limit on the rule card, goes to manager review, never to approval.

**Test:** `test_exactly_at_the_meal_limit_passes` and `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` show that ₹2,500 for grade 3 passes, while ₹2,501 goes to manager review. `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms an empty grade goes to manager review.

### FR-2: Check the 30-day deadline (FIN-003)

The expense date must be at most `max_age_days` (30) calendar days before today. Count the age as `(today - expense_date).days`. An expense exactly 30 days old passes. An expense 31 days old is refused under FIN-003.

**Test:** `test_thirty_days_old_passes` and `test_thirty_one_days_old_is_refused_by_fin_003` confirm the boundary.

### FR-3: Refuse duplicates (FIN-008)

A claim is a duplicate if an earlier claim from the same employee has the same vendor and expense date. Vendors match ignoring capitals and extra spaces: "Cafe  Aroma" and "CAFE AROMA" are the same vendor. Build a set of (normalized_vendor, date) pairs once from `earlier_claims`, so each check is a single lookup.

**Test:** `test_a_duplicate_is_refused_by_fin_008` shows "Cafe  Aroma " on 2026-12-07 is refused if an earlier claim has "CAFE AROMA" on 2026-12-07. `test_same_vendor_on_another_day_is_not_a_duplicate` confirms different dates are not duplicates.

### FR-4: Decision priority

Evaluate all three rules and record each check. If the claim is both a duplicate and past the deadline, refuse it under FIN-008 (duplicate wins). If only the deadline fails, refuse under FIN-003. If only the meal limit fails, manager review with no decided_by. If all three pass, approve with decided_by AUTO-001.

**Test:** `test_a_duplicate_wins_over_the_deadline` confirms FIN-008 takes precedence.

### FR-5: Check descriptions

Each check must record what was compared in plain words: the amount with commas and whole rupees against the grade's limit, the expense date and age in days, and whether the (vendor, date) pair was found in earlier claims.

**Test:** `test_each_check_says_what_was_compared` confirms every check has a non-empty `checked` string and a boolean `passed`.

## Guardrails

**G-1: Anything unclear goes to manager review, never to approval.** A missing grade, a grade with no limit, or any unexpected data goes to manager review with `decided_by = ""`. A person reviews it; the system never guesses.

**How enforced:** An `if` statement checks whether the grade exists in `rules["meal_limit"]`. If not, the meal limit check fails and the function returns manager review. The decision logic only returns "approved" if all three checks pass.

**G-2: Dates are compared as dates, never as text.** Parsing the expense_date string "YYYY-MM-DD" into `datetime.date` and subtracting it from today gives the correct age in days. Comparing date strings would give the wrong answer across month and year boundaries.

**How enforced:** `datetime.date.fromisoformat(claim["expense_date"])` parses the date, and `(today - expense_date).days` gives the age as an integer.

## How each requirement will be tested

Each requirement is tested by the locked tests in `tests/test_module4.py`:

- FR-1: `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`
- FR-2: `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`
- FR-3: `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`
- FR-4: `test_a_duplicate_wins_over_the_deadline`
- FR-5: `test_each_check_says_what_was_compared`

The integration test (`uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`) confirms the function works with the whole desk. The linter (`uv run check.py`) confirms code quality.
