# TT1_095

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_4_ambiguity_review`
- **Scenario:** In $project omitted key fields username and email and one record has a different address.city value
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `FILTER_VS_PROJECTION_AMBIGUITY`. Current issue codes: `WRONG_FIELD_VALUE`.

## Current-contract evaluation

Only one selected student (`horakm`) now uses `temporaryAddress.city` in the projection; every other student uses `address.city`. The selected document set is still established by the correct `$match` and window. The resulting wrong city is a value error, and alternative pairings of the two Brno-source rows do not create a different grading outcome. This does not reproduce the legacy filter-versus-projection ambiguity under current R20; it is an executable `WRONG_FIELD_VALUE` case.
