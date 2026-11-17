# TT1_078

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_2_relaxed_projection`
- **Scenario:** In $project named computed field with an unknown name bodovyPrumer outside allowedAliases
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `UNALLOWED_COMPUTED_FIELD_ALIAS (averageScore)`. Current issue codes: `MISSING_COMPUTED_FIELD`.

## Current-contract correction

The sort key now follows the computed alias before skip/limit. Stored output was derived from the unchanged reference rows and this explicit projection; confirm with the MongoDB runner.

## Current-contract correction

The corrected sort retains the reference window, but bodovyPrumer is outside allowedAliases; the primary computed field remains missing.
