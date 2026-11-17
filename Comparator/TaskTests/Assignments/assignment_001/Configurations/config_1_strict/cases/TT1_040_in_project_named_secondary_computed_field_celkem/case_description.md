# TT1_040

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $project named secondary computed field celkemKreditu instead of totalCredits
- **Expected verdict:** `PARTIALLY_CORRECT`
- **Issue adaptation:** Legacy issue classification: `WRONG_COMPUTED_FIELD_NAME (totalCredits)`. Current issue codes: `MISSING_COMPUTED_FIELD`, `EXTRA_FIELD`.

## Current-contract correction

The strict profile does not accept celkemKreditu as totalCredits. The secondary field is missing and the alias is extra.
