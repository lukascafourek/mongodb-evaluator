# TT1_029

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $project for topScores returned only scalar value $max: "$scores" instead of a 3-element array
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `WRONG_FIELD_TYPE (topScores)`. Current issue codes: `WRONG_FIELD_VALUE`.

## Current-contract correction

topScores is scalar instead of the required array.
