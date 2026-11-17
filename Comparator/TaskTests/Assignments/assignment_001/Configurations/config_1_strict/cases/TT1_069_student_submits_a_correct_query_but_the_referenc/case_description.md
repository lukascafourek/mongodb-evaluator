# TT1_069

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Profile:** `config_1_strict`
- **Scenario:** Student submits a correct query, but the reference query is missing "$" before "$scores" and "$completedCredits"
- **Case-local files:** `reference_query.mongodb.js` (override the corresponding shared file).
- **Expected verdict:** `CONFIG_ERROR` — `INVALID_REFERENCE_QUERY`.

The student query is correct, but the reference deliberately contains missing `$` prefixes in its arithmetic expressions.

The local reference is expected to fail at runtime; no case-local `ref_result.out` is provided. The inherited successful reference result must not be used.
