# TT3_023

- **Task:** `TASK03_APPROVED_THESIS_LOOKUP`
- **Configuration:** `config_1_strict`
- **Scenario:** Overwrote department via $mergeObjects, omitted thesis.supervisor, and computed totalPoints without bonusPoints
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `JOIN_FIELD_OVERWRITE (department), MISSING_NESTED_FIELD (thesis.supervisor), WRONG_COMPUTED_VALUE (totalPoints)`. Current issue codes: `WRONG_FIELD_VALUE`, `MISSING_FIELD`, `WRONG_COMPUTED_VALUE`.
- **Interpretation:** The current issue taxonomy assigns severe weight 0 to at least one historical partial mismatch.
- Original verdict PARTIALLY_CORRECT differs from the current mapped verdict INCORRECT.
