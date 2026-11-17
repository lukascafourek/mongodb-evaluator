# TT1_096

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Profile:** `config_5_invalid_configuration`
- **Scenario:** Reference query contains an error (missing "$" before "$scores" and "$completedCredits"), student query is correct
- **Case-local files:** `comparison.json`, `reference_query.mongodb.js` (override the corresponding shared files).
- **Expected verdict:** `CONFIG_ERROR` — `INVALID_REFERENCE_QUERY`.

The case reference fails at runtime because `$avg` and `$add` use field names without `$` prefixes. A valid case-local configuration isolates this reference failure from profile 5's unrelated contradictions.

The local reference is expected to fail at runtime; no case-local `ref_result.out` is provided. The inherited successful reference result must not be used.
