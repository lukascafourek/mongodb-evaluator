# TT1_028

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $project for topScores used $slice: [{ $sortArray: ... }, 1, 3] (wrong offset in $slice)
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `WRONG_ARRAY_SLICE (topScores)`. Current issue codes: `WRONG_FIELD_VALUE`.

## Current-contract correction

The selected documents are unchanged. topScores contains the wrong values; this is not WRONG_DOCUMENT_SET.
