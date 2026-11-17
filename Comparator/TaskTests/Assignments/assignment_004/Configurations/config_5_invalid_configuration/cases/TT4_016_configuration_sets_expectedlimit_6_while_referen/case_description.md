# TT4_016

- **Task:** `TASK04_ADVANCED_CERTIFICATION_FIND`
- **Configuration:** `config_5_invalid_configuration`
- **Scenario:** Configuration sets expectedLimit: 6 (while reference query has .limit(4)), documentKeyFields: ["personalNumber"], and find in both mandatory and forbiddenCommands
- **Expected verdict:** `CONFIG_ERROR`
- **Issue adaptation:** Legacy issue classification: `CONFIG_MISMATCH_LIMIT, CONFIG_MISMATCH_KEY_FIELD (personalNumber), CONFIG_CONTRADICTORY_COMMANDS (find)`. Current issue codes: `INVALID_COMPARISON_CONFIG`, `CONFIG_CONTRADICTORY_COMMANDS`.

## Current-contract correction

The shared fifth configuration has missing required reference fields/keys and contradictory command requirements. The reference query itself remains valid. Historical individual configuration/reference faults are retained in the description, not injected into this shared reference.
