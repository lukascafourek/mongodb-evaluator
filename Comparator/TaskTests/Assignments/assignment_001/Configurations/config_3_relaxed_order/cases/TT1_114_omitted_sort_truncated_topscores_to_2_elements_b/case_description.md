# TT1_114

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_3_relaxed_order`
- **Scenario:** Omitted $sort, truncated topScores to 2 elements, but used $sum instead of $avg for averageScore and omitted totalCredits
- **Expected verdict:** `PARTIALLY_CORRECT`
- **Issue adaptation:** Legacy issue classification: `WRONG_COMPUTED_VALUE (averageScore), MISSING_COMPUTED_FIELD (totalCredits)`. Current issue codes: `WRONG_COMPUTED_VALUE`, `MISSING_COMPUTED_FIELD`, `NESTED_ARRAY_TRUNCATED`.

## Current-contract correction

Both computations are secondary in this profile. The shortened array receives partial credit; document ordering is ignored.
