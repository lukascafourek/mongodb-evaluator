# TT1_113

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_2_relaxed_projection`
- **Scenario:** Added field phone: 1, flattened address into city/zip, but omitted required field email and named averageScore as bodovyPrumer
- **Expected verdict:** `PARTIALLY_CORRECT`
- **Issue adaptation:** Legacy issue classification: `MISSING_FIELD (email), UNALLOWED_COMPUTED_FIELD_ALIAS (averageScore)`. Current issue codes: `MISSING_FIELD`, `UNALLOWED_COMPUTED_FIELD_ALIAS`.

## Current-contract evaluation

The student uses the explicitly disallowed `bodovyPrumer` alias and sorts by that alias before applying skip/limit. The missing `email` is penalized separately. The current issue catalog now distinguishes `UNALLOWED_COMPUTED_FIELD_ALIAS` from an accepted alternate name; permitted `phone` and flattened address fields do not incur penalties.
