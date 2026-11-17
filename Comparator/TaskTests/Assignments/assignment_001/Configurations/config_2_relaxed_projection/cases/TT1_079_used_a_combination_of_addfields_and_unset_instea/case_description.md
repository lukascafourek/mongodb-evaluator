# TT1_079

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_2_relaxed_projection`
- **Scenario:** Used a combination of $addFields and $unset instead of $project stage (result is identical)
- **Expected verdict:** `CORRECT`
- **Query fixture correction:** `$unset` explicitly removes `address.street`, preserving the intended result-equivalent alternative without `$project`.
