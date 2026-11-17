# TT2_025

- **Task:** `TASK02_COMPLETED_ENROLLMENT_GROUPS`
- **Configuration:** `config_4_ambiguity_review`
- **Scenario:** In $project omitted semester and renamed averageGrade and enrollmentCount to val1 and val2 (which both equal 2 in Cybernetics | Summer)
- **Expected verdict:** `CORRECT`
- **Issue adaptation:** Legacy issue classification: `AMBIGUOUS_ROW_MATCH, AMBIGUOUS_COMPUTED_FIELD_MATCH`. Current issue codes: `ACCEPTABLE_PROJECTION_DIFFERENCE`, `FIELD_NAME_MISMATCH_ACCEPTED`.

## Current-contract evaluation

The query now projects `val1: "$averageGrade"` and `val2: "$enrollmentCount"` instead of looking up nonexistent fields. The sort happens before projection so the hidden semester still resolves ties. Under the current R20 rule, the duplicate Computer Science rows are exchangeable without affecting grading. A single Cybernetics row where both metrics equal 2 does not establish a material alternative computed-field mapping across the full result. The historical `NEEDS_REVIEW` scenario is therefore not demonstrable on this baseline; the corrected query is accepted in the relaxed profile.
