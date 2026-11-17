# TT1_100

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Profile:** `config_5_invalid_configuration`
- **Scenario:** Command $project is listed simultaneously in both mandatoryCommands and forbiddenCommands in the configuration
- **Case-local files:** `comparison.json` (override the corresponding shared file).
- **Expected verdict:** `CONFIG_ERROR` — `CONFIG_CONTRADICTORY_COMMANDS`.

The case configuration requires and forbids `$project` simultaneously. The shared reference is not changed.

The assignment reference query and result remain shared.
