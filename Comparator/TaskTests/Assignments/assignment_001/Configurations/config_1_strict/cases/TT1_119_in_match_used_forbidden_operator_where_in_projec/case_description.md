# TT1_119

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $match used forbidden operator $where, in $project omitted _id: 0, and in $sort omitted secondary sort by username
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `FORBIDDEN_COMMAND ($where), EXTRA_FIELD (_id), SECONDARY_ORDER_MISMATCH`. Current issue codes: `FORBIDDEN_COMMAND_USED`.
- **Interpretation:** This query requires MongoDB execution; the local oracle cannot evaluate this operation.

## Current-contract evaluation

The aggregation `$where` is rejected by MongoDB before result documents exist. The `.out` file is an expected-execution-error marker, not a synthetic stand-in for a successful query. The forbidden operator can be diagnosed structurally; potential projection and secondary-sort discrepancies cannot be asserted as observed output mismatches when execution fails. A separate prepared-result fixture would be needed to grade those independently.
