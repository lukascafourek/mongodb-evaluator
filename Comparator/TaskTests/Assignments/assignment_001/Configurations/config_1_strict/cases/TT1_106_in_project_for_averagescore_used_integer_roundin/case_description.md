# TT1_106

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $project for averageScore used integer rounding $round: [..., 0] and converted result to string via $toString
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `NUMERIC_PRECISION_MISMATCH (averageScore), WRONG_FIELD_TYPE (averageScore)`. Current issue codes: `WRONG_COMPUTED_VALUE`.
- The current expectation is justified in the correction below; the source classification is historical.

## Current-contract correction

The primary computed numeric value is rounded outside tolerance and serialized as a string.
- **MongoDB fixture correction:** `$toString` of the rounded average yields strings such as `"86"` and `"85"`, without `.0`.
