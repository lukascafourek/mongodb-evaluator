# TT4_006

- **Task:** `TASK04_ADVANCED_CERTIFICATION_FIND`
- **Configuration:** `config_1_strict`
- **Scenario:** In find() projection specified examScores: 1 without $slice: -2 (returned all 4 elements of examScores instead of the last 2)
- **Expected verdict:** `PARTIALLY_CORRECT`
- **Issue adaptation:** Legacy issue classification: `EXTRA_ARRAY_ELEMENT (examScores)`. Current issue codes: `EXTRA_ARRAY_ITEM`.
