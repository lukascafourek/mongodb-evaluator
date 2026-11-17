# TT1_104

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $project for topScores sorted values ascending and simultaneously used $slice: [..., 2] instead of 3
- **Expected verdict:** `PARTIALLY_CORRECT`
- **Issue adaptation:** Legacy issue classification: `ARRAY_ORDER_MISMATCH (topScores), TRUNCATED_ARRAY (topScores)`. Current issue codes: `ARRAY_ORDER_MISMATCH`, `NESTED_ARRAY_TRUNCATED`.
