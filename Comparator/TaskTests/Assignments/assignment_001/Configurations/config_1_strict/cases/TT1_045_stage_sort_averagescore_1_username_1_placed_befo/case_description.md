# TT1_045

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** Stage $sort: { averageScore: -1, username: 1 } placed before $project (where averageScore does not exist yet)
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `SORT_BEFORE_COMPUTATION, ORDER_MISMATCH`. Current issue codes: `WRONG_DOCUMENT_SET`.
- The current expectation is justified in the correction below; the source classification is historical.

## Current-contract correction

Sorting before averageScore exists changes the window membership.
