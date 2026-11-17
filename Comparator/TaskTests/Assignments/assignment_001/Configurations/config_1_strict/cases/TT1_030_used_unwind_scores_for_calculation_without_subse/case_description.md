# TT1_030

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** Used $unwind: "$scores" for calculation without subsequent $group (each student appears multiple times in output)
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `UNWIND_WITHOUT_GROUP`. Current issue codes: `WRONG_GROUPING`.
