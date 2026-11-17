# TT1_085

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_3_relaxed_order`
- **Scenario:** In $project for topScores used $slice: [..., 2] instead of 3 (returned only 2 highest values)
- **Expected verdict:** `PARTIALLY_CORRECT`

## Current-contract correction

allowSubsetAsPartial accepts a subset with partial credit, not full credit.
