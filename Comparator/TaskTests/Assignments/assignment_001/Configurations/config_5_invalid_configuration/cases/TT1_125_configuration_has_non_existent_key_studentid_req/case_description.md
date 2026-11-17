# TT1_125

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_5_invalid_configuration`
- **Scenario:** Configuration has non-existent key studentId, required field birthDate missing in ref. result, and $project in both mandatory and forbiddenCommands
- **Expected verdict:** `CONFIG_ERROR`
- **Issue adaptation:** Legacy issue classification: `CONFIG_MISMATCH_KEY_FIELD (studentId), CONFIG_MISMATCH_MISSING_REF_FIELD (birthDate), CONFIG_CONTRADICTORY_COMMANDS ($project)`. Current issue codes: `INVALID_COMPARISON_CONFIG`, `CONFIG_CONTRADICTORY_COMMANDS`.

## Current-contract correction

The shared fifth configuration has missing required reference fields/keys and contradictory command requirements. The reference query itself remains valid. Historical individual configuration/reference faults are retained in the description, not injected into this shared reference.
