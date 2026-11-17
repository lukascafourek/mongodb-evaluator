# TT1_121

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_2_relaxed_projection`
- **Scenario:** In $project omitted _id: 0, added phone: 1, flattened address into city and zip, named averageScore as prumer and totalCredits as celkemKreditu
- **Expected verdict:** `CORRECT`

## Current-contract correction

The sort key now follows the computed alias before skip/limit. Stored output was derived from the unchanged reference rows and this explicit projection; confirm with the MongoDB runner.
