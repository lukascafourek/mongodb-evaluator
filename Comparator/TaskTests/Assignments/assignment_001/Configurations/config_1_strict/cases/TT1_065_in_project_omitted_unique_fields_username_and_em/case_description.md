# TT1_065

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $project omitted unique fields username and email and two returned documents share identical city and scores
- **Expected verdict:** `PARTIALLY_CORRECT`
- **Issue adaptation:** Legacy issue classification: `AMBIGUOUS_ROW_MATCH`. Current issue codes: `MISSING_FIELD`.

## Current-contract evaluation

The two Brno rows are identical after omitting `username` and `email`. Either row pairing gives the same missing-field penalty, so R20 does not treat the permutation as material ambiguity. The strict profile still requires both ordinary fields, making this a partial projection error rather than `NEEDS_REVIEW`.
