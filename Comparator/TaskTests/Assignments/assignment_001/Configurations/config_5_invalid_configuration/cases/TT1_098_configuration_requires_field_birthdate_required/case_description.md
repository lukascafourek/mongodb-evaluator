# TT1_098

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Profile:** `config_5_invalid_configuration`
- **Scenario:** Configuration requires field birthDate (required: true) in regularFields, which the reference query does not return
- **Case-local files:** `comparison.json` (override the corresponding shared file).
- **Expected verdict:** `CONFIG_ERROR` — `INVALID_COMPARISON_CONFIG`.

The case configuration requires `birthDate` in the reference output; the otherwise correct shared reference does not return it.

The assignment reference query and result remain shared.
