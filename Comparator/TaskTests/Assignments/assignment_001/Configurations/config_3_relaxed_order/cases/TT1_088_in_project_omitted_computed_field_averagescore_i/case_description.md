# TT1_088

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_3_relaxed_order`
- **Scenario:** In $project omitted computed field averageScore (isPrimaryGoal set to false)
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `MISSING_COMPUTED_FIELD (averageScore)`. Current issue codes: `WRONG_DOCUMENT_SET`, `MISSING_COMPUTED_FIELD`.
- The current expectation is justified in the correction below; the source classification is historical.

## Current-contract correction

averageScore is secondary in this profile. Its omission also breaks the sort before the window and changes document membership.
