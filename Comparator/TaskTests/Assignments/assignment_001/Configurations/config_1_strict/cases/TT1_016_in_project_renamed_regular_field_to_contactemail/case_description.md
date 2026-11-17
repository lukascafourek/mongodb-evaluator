# TT1_016

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $project renamed regular field to contactEmail: "$email"
- **Expected verdict:** `PARTIALLY_CORRECT`
- **Issue adaptation:** Legacy issue classification: `WRONG_FIELD_NAME (email)`. Current issue codes: `MISSING_FIELD`, `EXTRA_FIELD`.
- The current expectation is justified in the correction below; the source classification is historical.

## Current-contract correction

The email field is missing and contactEmail is extra under exact projection.
