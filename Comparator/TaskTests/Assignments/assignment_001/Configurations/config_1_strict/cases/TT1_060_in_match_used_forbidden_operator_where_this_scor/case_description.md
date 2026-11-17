# TT1_060

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $match used forbidden operator $where: "this.scores.length > 0" (result is otherwise identical)
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `FORBIDDEN_COMMAND ($where)`. Current issue codes: `FORBIDDEN_COMMAND_USED`.
- **Interpretation:** This query requires MongoDB execution; the local oracle cannot evaluate this operation.

## MongoDB execution

The forbidden command is also rejected by MongoDB inside aggregation $match. No successful student result is expected.
