# TT3_008

- **Task:** `TASK03_APPROVED_THESIS_LOOKUP`
- **Configuration:** `config_1_strict`
- **Scenario:** Used $replaceRoot: { newRoot: { $mergeObjects: ["$$ROOT", "$thesis"] } } before $project, overwriting students.department with theses.department
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `JOIN_FIELD_OVERWRITE (department)`. Current issue codes: `WRONG_FIELD_VALUE`.
- **Interpretation:** The current issue taxonomy assigns severe weight 0 to at least one historical partial mismatch.
- Original verdict PARTIALLY_CORRECT differs from the current mapped verdict INCORRECT.
