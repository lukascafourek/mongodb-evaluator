# TT1_035

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $project for averageScore used integer rounding $round: [{ $avg: "$scores" }, 0]
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `NUMERIC_PRECISION_MISMATCH (averageScore)`. Current issue codes: `WRONG_COMPUTED_VALUE`.
- The current expectation is justified in the correction below; the source classification is historical.

## Current-contract correction

Rounding averageScore to an integer exceeds the declared tolerance for the primary computed field.
