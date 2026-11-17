# TT1_063

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** Used a combination of $addFields and $unset instead of $project stage (result is otherwise identical)
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `MISSING_MANDATORY_COMMAND ($project)`. Current issue codes: `REQUIRED_COMMAND_MISSING`.
- **Query fixture correction:** `$unset` explicitly removes `address.street` so the `$addFields` alternative has the intended output shape; the mandatory `$project` rule remains violated.
