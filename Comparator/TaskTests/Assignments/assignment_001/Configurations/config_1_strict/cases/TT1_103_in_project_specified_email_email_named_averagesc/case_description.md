# TT1_103

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $project specified Email: "$email", named averageScore as prumer, and named totalCredits as celkemKreditu
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `FIELD_NAME_CASE_MISMATCH (email), WRONG_COMPUTED_FIELD_NAME (averageScore), WRONG_COMPUTED_FIELD_NAME (totalCredits)`. Current issue codes: `WRONG_DOCUMENT_SET`, `MISSING_COMPUTED_FIELD`, `MISSING_FIELD`, `EXTRA_FIELD`.
- The current expectation is justified in the correction below; the source classification is historical.

## Current-contract correction

Strict aliases are disabled. The primary computation and email are missing under their required names, and sorting before the window uses the missing averageScore.
