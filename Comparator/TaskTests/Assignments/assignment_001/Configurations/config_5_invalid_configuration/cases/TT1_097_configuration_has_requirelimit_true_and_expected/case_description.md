# TT1_097

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Profile:** `config_5_invalid_configuration`
- **Scenario:** Configuration has requireLimit: true and expectedLimit: 5, but the reference query has $limit: 3
- **Case-local files:** `comparison.json`, `reference_query.mongodb.js`, `ref_result.out` (override the corresponding shared files).
- **Expected verdict:** `CONFIG_ERROR` — `INVALID_COMPARISON_CONFIG`.

The case reference uses `$limit: 3`, but the case configuration requires a five-row window. The local reference result therefore contains three rows.

The case-local `ref_result.out` records the three documents returned by the overridden reference.
