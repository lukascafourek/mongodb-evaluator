# TT3_021

- **Task:** `TASK03_APPROVED_THESIS_LOOKUP`
- **Configuration:** `config_5_invalid_configuration`
- **Scenario:** Configuration sets documentKeyFields: ["thesisCode"], requires field opponentName, and lists $lookup in both mandatory and forbiddenCommands
- **Expected verdict:** `CONFIG_ERROR`
- **Issue adaptation:** Legacy issue classification: `CONFIG_MISMATCH_KEY_FIELD (thesisCode)`. Current issue codes: `INVALID_COMPARISON_CONFIG`, `CONFIG_CONTRADICTORY_COMMANDS`.

## Current-contract correction

The shared fifth configuration has missing required reference fields/keys and contradictory command requirements. The reference query itself remains valid. Historical individual configuration/reference faults are retained in the description, not injected into this shared reference.
