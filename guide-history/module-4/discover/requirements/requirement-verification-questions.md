# Requirement verification questions: Module 4

## Questions

### Q1: When a claim is exactly 30 days old, does it pass or fail FIN-003?

The docstring says "at most max_age_days old passes (30 days passes, 31 fails)". The test `test_thirty_days_old_passes` confirms that expense_date 2026-11-09 with today 2026-12-09 (which is exactly 30 days) passes.

**Options:**
- A. 30 days old passes (days_old = 30) ✓ **Recommended**
- B. Only 29 days or less passes
- C. Other (please describe)

**Why:** The docstring and test both say 30 days passes, and that is `today - expense_date == 30 days`.

**[Answer]:**A. Today (the course date from APP_NOW) minus the expense date: 30 days passes, and 31 days or more fails and is refused under FIN-003.

---

### Q2: When comparing vendors for duplicates, should punctuation (like "&" or ".") be treated the same as spaces?

For example, is "Cafe & Co." the same vendor as "Cafe  Co"?

**Options:**
- A. No, only normalize capitals and extra spaces as the task says ✓ **Recommended**
- B. Yes, treat punctuation like spaces
- C. Other (please describe)

**Why:** The task rule says "comparing vendors without regard to capitals or extra spaces" and gives the example "Cafe  Aroma" matching "CAFE AROMA". That is a capitals-and-spaces rule only. Changing punctuation would be a different rule.

**[Answer]:**A. Only normalize capitals and extra spaces (uppercase and collapse/strip whitespace). Build a set of (vendor, date) pairs once from earlier_claims and look each new claim up in it.

---

### Q3: Which rule decides the outcome when multiple rules fail?

For example, a claim that is both a duplicate and past the deadline.

**Options:**
- A. The first rule that fails in order (FIN-001, FIN-003, FIN-008) decides
- B. FIN-008 (duplicate) takes precedence ✓ **Recommended**
- C. FIN-003 (deadline) takes precedence
- D. Other (please describe)

**Why:** The test `test_a_duplicate_wins_over_the_deadline` says a claim that is both a duplicate and past deadline returns `decided_by == "FIN-008"`. So duplicate wins.

**[Answer]:**B. Always evaluate and record all three checks. If a claim is both a duplicate and late, refuse it under FIN-008. For FIN-001, a claim exactly at the meal limit passes, while one rupee over or a grade with no limit on the rule card goes to manager_review (never approved). When all three rules pass, decided_by is "AUTO-001". Each check's description should state what was compared in plain words with whole rupees and commas (for example, "₹1,200 against the grade 3 limit of ₹2,500").

---

## Assumptions

1. **Vendor normalization:** I'll normalize vendors by converting to uppercase and collapsing any sequence of whitespace (spaces, tabs) into a single space, then stripping leading and trailing spaces. That makes "Cafe  Aroma ", "CAFE AROMA", and "cafe aroma" all normalize to "CAFE AROMA".

2. **Date comparison:** I'll parse `expense_date` from the claim (which arrives as a string "YYYY-MM-DD") into a `datetime.date` object for comparison with `today`. The age in days is `(today - expense_date).days`.

3. **Unknown grade:** If the employee's grade is an empty string or not in the meal_limit dictionary, the claim goes to manager_review with `decided_by = ""`.

4. **Check order:** I'll evaluate all three rules in order (FIN-001, FIN-003, FIN-008) and record each check. If FIN-008 fails (duplicate), I'll return refused with FIN-008 immediately. If FIN-003 fails (deadline) but FIN-008 passes, I'll return refused with FIN-003. Only if all three pass will I return approved with AUTO-001.

5. **Return shape:** Every return will have `{"decision": ..., "decided_by": ..., "checks": [...]}` where checks is a list of three check dictionaries in the order FIN-001, FIN-003, FIN-008.
