# TT1_089

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_3_relaxed_order`
- **Scenario:** In $project for averageScore used $sum instead of $avg (isPrimaryGoal set to false)
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `WRONG_COMPUTED_VALUE (averageScore)`. Current issue codes: `WRONG_DOCUMENT_SET`, `WRONG_COMPUTED_VALUE`.
- The current expectation is justified in the correction below; the source classification is historical.

## Current-contract correction

averageScore is secondary, but sorting by the incorrect sum changes the selected document set.
