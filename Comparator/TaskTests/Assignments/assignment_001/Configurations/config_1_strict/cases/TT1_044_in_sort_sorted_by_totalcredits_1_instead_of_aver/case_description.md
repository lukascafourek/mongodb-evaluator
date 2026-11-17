# TT1_044

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $sort sorted by { totalCredits: -1 } instead of { averageScore: -1, username: 1 } over the same document set
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `WRONG_SORT_FIELD`. Current issue codes: `WRONG_DOCUMENT_SET`.
- The current expectation is justified in the correction below; the source classification is historical.

## Current-contract correction

Sorting by totalCredits before the window selects a different set of students.
