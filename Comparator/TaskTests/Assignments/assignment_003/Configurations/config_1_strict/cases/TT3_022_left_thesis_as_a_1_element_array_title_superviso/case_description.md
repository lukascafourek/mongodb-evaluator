# TT3_022

- **Task:** `TASK03_APPROVED_THESIS_LOOKUP`
- **Configuration:** `config_1_strict`
- **Scenario:** Left thesis as a 1-element array [{ title, supervisor }], omitted $sortArray on reviewScores, and omitted secondary sort username: 1
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `LOOKUP_ARRAY_NOT_UNWRAPPED (thesis), ARRAY_ORDER_MISMATCH (reviewScores), SECONDARY_ORDER_MISMATCH`. Current issue codes: `WRONG_FIELD_VALUE`, `ARRAY_ORDER_MISMATCH`, `ORDER_MISMATCH`.
- The current expectation is justified in the correction below; the source classification is historical.

## Current-contract correction

thesis has the wrong nested type, reviewScores has the wrong order and document tie ordering differs.
