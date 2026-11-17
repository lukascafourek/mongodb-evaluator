# TT1_076

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_2_relaxed_projection`
- **Scenario:** In $project named primary computed field prumer (or avgScore) instead of averageScore
- **Expected verdict:** `CORRECT`

## Current-contract correction

The sort key now follows the computed alias before skip/limit. Stored output was derived from the unchanged reference rows and this explicit projection; confirm with the MongoDB runner.
