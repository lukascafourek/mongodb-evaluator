# TT1_110

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $project mapped email: "$phone", completely omitted address object, and omitted $limit stage in pipeline
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `WRONG_FIELD_VALUE (email), MISSING_FIELD (address), MISSING_LIMIT`. Current issue codes: `WRONG_FIELD_VALUE`, `MISSING_FIELD`, `MISSING_REQUIRED_LIMIT`.
- **Interpretation:** The current issue taxonomy assigns severe weight 0 to at least one historical partial mismatch.
- Original verdict PARTIALLY_CORRECT differs from the current mapped verdict INCORRECT.
