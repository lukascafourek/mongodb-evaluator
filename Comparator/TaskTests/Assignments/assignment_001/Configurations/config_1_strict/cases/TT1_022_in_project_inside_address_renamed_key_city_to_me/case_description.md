# TT1_022

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $project inside address renamed key city to mesto: "$address.city"
- **Expected verdict:** `PARTIALLY_CORRECT`
- **Issue adaptation:** Legacy issue classification: `WRONG_NESTED_FIELD_NAME (address.city)`. Current issue codes: `MISSING_FIELD`, `EXTRA_FIELD`.
- The current expectation is justified in the correction below; the source classification is historical.

## Current-contract correction

address.city is missing and address.mesto is extra under the nested projection policy.
