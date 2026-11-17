# TT4_015

- **Task:** `TASK04_ADVANCED_CERTIFICATION_FIND`
- **Configuration:** `config_4_ambiguity_review`
- **Scenario:** In find() projection suppressed _id: 0 and omitted unique fields username and email (leaving only department, gpa, contact, examScores)
- **Expected verdict:** `CORRECT`
- **Issue adaptation:** Legacy issue classification: `AMBIGUOUS_ROW_MATCH`. Current issue codes: `ACCEPTABLE_PROJECTION_DIFFERENCE`.

## Current-contract evaluation

The two identical Cybernetics rows have equivalent pairings, so R20 does not justify a review issue. The profile ignores top-level projection differences, and the required nested `contact.city`/`contact.zip` fields are retained. Omitting `_id`, `username` and `email` is accepted here.
