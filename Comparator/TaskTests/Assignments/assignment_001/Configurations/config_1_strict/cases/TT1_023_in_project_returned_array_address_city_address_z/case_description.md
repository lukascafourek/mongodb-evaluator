# TT1_023

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $project returned array ["$address.city", "$address.zip"] instead of sub-object address
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `WRONG_FIELD_TYPE (address)`. Current issue codes: `WRONG_FIELD_VALUE`.
- The current expectation is justified in the correction below; the source classification is historical.

## Current-contract correction

address is an array instead of the required object.
