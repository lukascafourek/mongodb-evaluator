# TT1_067

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $project named computed fields vypocet1 and vypocet2 for records with identical average and credits values
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `AMBIGUOUS_COMPUTED_FIELD_MATCH`. Current issue codes: `MISSING_COMPUTED_FIELD`, `EXTRA_FIELD`.

## Current-contract evaluation

Sorting now uses `vypocet1` before skip/limit, so it selects the reference's five students. In this strict configuration `computedFields.allowDifferentName` is false: neither `vypocet1` nor `vypocet2` is an accepted computed-field name, and the primary `averageScore` is missing. A coincident value of 85 in one row does not justify `AMBIGUOUS_FIELD_MATCH` or a review verdict.
