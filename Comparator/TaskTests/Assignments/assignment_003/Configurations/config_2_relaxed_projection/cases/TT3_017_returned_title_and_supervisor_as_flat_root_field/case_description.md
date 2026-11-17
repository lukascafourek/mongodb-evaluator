# TT3_017

- **Task:** `TASK03_APPROVED_THESIS_LOOKUP`
- **Configuration:** `config_2_relaxed_projection`
- **Scenario:** Returned title and supervisor as flat root fields instead of nested object thesis and renamed averageReviewScore to avgReviewScore
- **Expected verdict:** `CORRECT`

## Current-contract correction

The sort key now follows the computed alias before skip/limit. Stored output was derived from the unchanged reference rows and this explicit projection; confirm with the MongoDB runner.
