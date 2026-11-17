# TT1_122

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_3_relaxed_order`
- **Scenario:** Query written via find() instead of aggregate, omitted document sorting, sorted topScores ascending, and truncated it to 2 elements
- **Expected verdict:** `INCORRECT`
- **Interpretation:** The legacy relaxed policy accepted find() without required computed values. The current explicit task configuration still requires the derived fields and aggregate operation.
- Original verdict CORRECT differs from the current mapped verdict INCORRECT.
