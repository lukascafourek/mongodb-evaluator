# TT2_020

- **Task:** `TASK02_COMPLETED_ENROLLMENT_GROUPS`
- **Configuration:** `config_4_ambiguity_review`
- **Scenario:** In $project omitted field semester (leaving only department as visible group identifier)
- **Expected verdict:** `CORRECT`
- **Issue adaptation:** Legacy issue classification: `AMBIGUOUS_ROW_MATCH`. Current issue codes: `ACCEPTABLE_PROJECTION_DIFFERENCE`.

## Current-contract evaluation

`semester` is omitted under the relaxed projection profile. The two Computer Science rows are otherwise identical, and all possible 1:1 pairings produce the same result and diagnostics. R20 requires material changes to grading for `AMBIGUOUS_ROW_MATCH`; the historical review verdict is therefore replaced by an accepted projection difference.
