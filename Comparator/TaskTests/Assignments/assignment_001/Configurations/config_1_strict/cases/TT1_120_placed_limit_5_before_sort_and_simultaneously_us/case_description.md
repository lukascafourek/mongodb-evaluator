# TT1_120

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** Placed $limit: 5 before $sort and simultaneously used a combination of $addFields and $unset instead of mandatory $project
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `PIPELINE_STAGE_ORDER_ERROR ($limit before $sort), MISSING_MANDATORY_COMMAND ($project)`. Current issue codes: `WRONG_DOCUMENT_SET`, `REQUIRED_COMMAND_MISSING`.
- **Query fixture correction:** `$unset` explicitly removes `address.street`; the `$limit` stage-order and mandatory-command violations remain.
