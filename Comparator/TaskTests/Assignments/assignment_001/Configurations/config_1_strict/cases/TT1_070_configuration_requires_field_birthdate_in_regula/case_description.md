# TT1_070

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Profile:** `config_1_strict`
- **Scenario:** Configuration requires field birthDate in regularFields, which the reference query does not return at all
- **Case-local files:** `comparison.json` (override the corresponding shared file).
- **Expected verdict:** `CONFIG_ERROR` — `INVALID_COMPARISON_CONFIG`.

The case configuration requires `birthDate`, which the shared valid reference omits.

The assignment reference query and result remain shared.
