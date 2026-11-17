# TT1_061

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $project used forbidden operator $function to calculate average (result is otherwise identical)
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `FORBIDDEN_COMMAND ($function)`. Current issue codes: `FORBIDDEN_COMMAND_USED`.
- **Interpretation:** This query requires MongoDB execution; the local oracle cannot evaluate this operation.
