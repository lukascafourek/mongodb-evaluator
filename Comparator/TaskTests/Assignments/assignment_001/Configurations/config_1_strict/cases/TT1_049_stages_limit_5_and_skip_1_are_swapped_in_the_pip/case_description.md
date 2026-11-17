# TT1_049

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** Stages $limit: 5 and $skip: 1 are swapped in the pipeline (first $limit: 5, then $skip: 1)
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `PIPELINE_STAGE_ORDER_ERROR ($skip after $limit)`. Current issue codes: `WRONG_DOCUMENT_SET`.
- **Interpretation:** The current issue taxonomy assigns severe weight 0 to at least one historical partial mismatch.
- Original verdict PARTIALLY_CORRECT differs from the current mapped verdict INCORRECT.
