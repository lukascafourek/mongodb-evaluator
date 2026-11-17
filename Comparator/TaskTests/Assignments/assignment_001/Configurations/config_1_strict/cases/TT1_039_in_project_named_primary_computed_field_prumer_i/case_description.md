# TT1_039

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $project named primary computed field prumer instead of averageScore
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `WRONG_COMPUTED_FIELD_NAME (averageScore)`. Current issue codes: `WRONG_DOCUMENT_SET`, `MISSING_COMPUTED_FIELD`.
- The current expectation is justified in the correction below; the source classification is historical.

## Current-contract correction

The strict profile does not accept prumer as averageScore. Sorting on the missing averageScore also selects different students.
