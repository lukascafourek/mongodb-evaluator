# TT1_099

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Profile:** `config_5_invalid_configuration`
- **Scenario:** Configuration sets documentKeyFields: ["studentId"], but field studentId does not exist in the reference result
- **Case-local files:** `comparison.json` (override the corresponding shared file).
- **Expected verdict:** `CONFIG_ERROR` — `INVALID_COMPARISON_CONFIG`.

The case configuration requires `studentId` as a document key, but the reference output contains no such field.

The assignment reference query and result remain shared.
