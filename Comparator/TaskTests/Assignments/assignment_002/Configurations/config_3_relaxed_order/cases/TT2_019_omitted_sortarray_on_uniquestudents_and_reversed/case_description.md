# TT2_019

- **Task:** `TASK02_COMPLETED_ENROLLMENT_GROUPS`
- **Configuration:** `config_3_relaxed_order`
- **Scenario:** Omitted $sortArray on uniqueStudents and reversed document $sort to { averageGrade: -1 } over the same set of groups
- **Expected verdict:** `INCORRECT`
- **Interpretation:** The original relaxed-order verdict ignored changed window membership. The current design does not treat differing document sets as correct.
- Original verdict CORRECT differs from the current mapped verdict INCORRECT.
