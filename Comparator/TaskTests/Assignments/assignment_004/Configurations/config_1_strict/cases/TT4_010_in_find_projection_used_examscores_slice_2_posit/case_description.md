# TT4_010

- **Task:** `TASK04_ADVANCED_CERTIFICATION_FIND`
- **Configuration:** `config_1_strict`
- **Scenario:** In find() projection used examScores: { $slice: 2 } (positive 2) instead of { $slice: -2 } (returned first 2 exam scores instead of last 2)
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `WRONG_ARRAY_SLICE (examScores)`. Current issue codes: `WRONG_FIELD_VALUE`.

## Current-contract correction

The student documents match, but examScores contains the first rather than last two values.
