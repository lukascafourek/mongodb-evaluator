# TT1_038

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $project for totalCredits omitted "$" prefix on "$extraCredits" (field result is null / error)
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `NULL_COMPUTED_VALUE (totalCredits)`. Current issue codes: `INVALID_QUERY`.
- The current expectation is justified in the correction below; the source classification is historical.

## Current-contract correction

The nonnumeric $add operand must produce a MongoDB runtime error. The previous Python interpreter exception object was removed; it was not a database result.
