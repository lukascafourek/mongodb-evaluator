# TT1_117

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $project used $sum instead of $avg for primary calculation averageScore, reversed topScores order, and added field phone: 1
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `WRONG_COMPUTED_VALUE (averageScore), ARRAY_ORDER_MISMATCH (topScores), EXTRA_FIELD (phone)`. Current issue codes: `WRONG_COMPUTED_VALUE`, `ARRAY_ORDER_MISMATCH`, `EXTRA_FIELD`.
