# TT1_055

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $match changed condition to status: "inactive"
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `WRONG_DOCUMENT_SET`. Current issue codes: `MISSING_DOCUMENT`.

## Current-contract correction

The inactive filter returns no documents instead of the required students.
