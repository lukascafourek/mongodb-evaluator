# TT1_041

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $sort changed primary sort direction to { averageScore: 1, username: 1 } over the same set of 5 documents
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `ORDER_MISMATCH`. Current issue codes: `WRONG_DOCUMENT_SET`.

## Current-contract correction

Reversing sort before skip/limit changes the selected students, not just their order.
