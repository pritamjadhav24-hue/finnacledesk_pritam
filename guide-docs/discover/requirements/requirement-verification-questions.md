# Module 3a: Requirement Verification Questions

## Questions

### 1. How should the tool handle an employee ID that exists in employees.csv but has no claims?
**Options:**
- A. Return an empty list `[]`
- B. Return an error message
- C. Return null
- D. Other (please describe)

**Recommended:** A
**Why:** An employee with no claims is a valid state; an empty list is the natural representation in JSON.

[Answer]:A. Return an empty list [] as the test expects. Also read the CSV file on every call so the data is always up to date.

### 2. Should the tool validate that the asker_id exists in employees.csv before looking up claims?
**Options:**
- A. Yes, raise an error if the employee doesn't exist
- B. No, just return an empty list if no claims match
- C. Log a warning but return an empty list
- D. Other (please describe)

**Recommended:** B
**Why:** The test shows `claims_for("E999")` expects an empty list, not an error. The asker_id comes from the system, so if it's wrong, that's a desk configuration problem, not something the tool should block.

[Answer]:B. No just return an empty list if no claims match. Also the tool must take no inputs at all—it only reads who is asking from _meta.

### 3. What fields from expense_claims.csv should the tool return?
**Options:**
- A. All fields: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on
- B. Only the fields listed in the test: claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on (exclude decided_by)
- C. A minimal set: claim_id, expense_date, amount, status
- D. Other (please describe)

**Recommended:** B
**Why:** The test checks for eight fields including `submitted_on` but not `decided_by`. Since `decided_by` is likely internal (AUTO-001 looks like a system ID), it's reasonable to exclude it from what an employee sees.

[Answer]:A. Return every column in data/expense_claims.csv including decided_by. Keep an empty decided_by as an empty value for pending claims keep dates as YYYY-MM-DD and sort newest first by expense_date.

### 4. How should amounts be formatted in the JSON response?
**Options:**
- A. As numbers: 650
- B. As strings with rupee symbol: "₹650"
- C. As numbers, with the description stating they are in rupees
- D. Other (please describe)

**Recommended:** C
**Why:** JSON conventionally represents amounts as numbers for calculations. The tool's description will tell the model the amounts are in rupees, so the model can format them in its reply.

[Answer]:C. Return amounts as whole numbers (with no ₹ sign) and state in the tool description that amounts are in rupees.

### 5. What error message should appear when asker_id is missing from _meta?
**Options:**
- A. "Missing asker_id in request metadata"
- B. "No asker specified"
- C. Any message containing the word "asker" (the test only checks that "asker" appears)
- D. Other (please describe)

**Recommended:** C (specifically: "No asker specified in request metadata")
**Why:** The test just checks that "asker" is in the error message (case-insensitive). A clear message helps anyone debugging.

[Answer]:A. "Missing asker_id in request metadata" (the error message must include the word "asker").

## Assumptions

1. **CSV format is stable:** The expense_claims.csv structure won't change during this module. The file has a header row and consistent columns.

2. **Dates are already YYYY-MM-DD:** The CSV contains dates like "2026-12-07", so no parsing or reformatting is needed.

3. **Newest first means by expense_date:** "Newest first" refers to the expense_date field, not submitted_on. The test shows E012's claims ordered EXP-0031 (2026-12-02) before EXP-0027 (2026-11-20).

4. **The CSV is small enough to read entirely:** Since this is a learning project with synthetic data, we can read the whole CSV into memory. A production system would use a database with indexed queries.

5. **No concurrent writes:** The tool only reads the CSV; nothing else is writing to it while the tool runs.

6. **UTF-8 encoding:** The CSV files use UTF-8 (standard for Python csv module with modern files).
