# TT1_036

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $project for averageScore converted result to string via $toString (e.g., "86.25")
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `WRONG_FIELD_TYPE (averageScore)`. Current issue codes: `WRONG_COMPUTED_VALUE`.
- The current expectation is justified in the correction below; the source classification is historical.

## Current-contract correction

The primary numeric averageScore is returned as a string.
- **MongoDB fixture correction:** `$toString` renders the whole-number average as `"85"`, not `"85.0"`.
