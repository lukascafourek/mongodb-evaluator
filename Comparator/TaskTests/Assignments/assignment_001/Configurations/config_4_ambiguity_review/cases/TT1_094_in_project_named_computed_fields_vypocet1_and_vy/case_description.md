# TT1_094

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_4_ambiguity_review`
- **Scenario:** In $project named computed fields vypocet1 and vypocet2 for records sharing the same numeric value of average and credits
- **Expected verdict:** `CORRECT`
- **Issue adaptation:** Legacy issue classification: `AMBIGUOUS_COMPUTED_FIELD_MATCH`. Current issue codes: `FIELD_NAME_MISMATCH_ACCEPTED`.

## Current-contract evaluation

Sorting now uses `vypocet1` before skip/limit, yielding the intended reference document window. This profile permits alternative computed-field names. Values across the returned rows identify `vypocet1` and `vypocet2` uniquely; one row with equal numbers does not create an outcome-sensitive field ambiguity. The original review expectation is not supported by R20 and is replaced by an accepted name difference.
