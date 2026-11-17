# TT1_092

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_4_ambiguity_review`
- **Scenario:** In $project omitted unique fields username and email and two returned documents share identical city and scores
- **Expected verdict:** `CORRECT`
- **Issue adaptation:** Legacy issue classification: `AMBIGUOUS_ROW_MATCH`. Current issue codes: `ACCEPTABLE_PROJECTION_DIFFERENCE`.

## Current-contract evaluation

The two identical Brno rows can be paired in either order without changing any diagnostics. The relaxed projection permits the omitted `username` and `email`, so R20 does not support `AMBIGUOUS_ROW_MATCH`; the difference is informational and the case is `CORRECT`.
