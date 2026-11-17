# TT1_081

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_3_relaxed_order`
- **Scenario:** In $sort changed sort direction to { averageScore: 1, username: 1 }
- **Expected verdict:** `INCORRECT`
- **Interpretation:** The original relaxed-order verdict ignored changed window membership. The current design does not treat differing document sets as correct.
- Original verdict CORRECT differs from the current mapped verdict INCORRECT.
