# TT1_108

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $project omitted _id: 0, for topScores omitted $slice (returned all elements), and in $limit specified 3 instead of 5
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `EXTRA_FIELD (_id), EXTRA_ARRAY_ELEMENT (topScores), EXTRA_LIMIT`. Current issue codes: `MISSING_DOCUMENT`, `EXTRA_FIELD`, `EXTRA_ARRAY_ITEM`.
- The current expectation is justified in the correction below; the source classification is historical.

## Current-contract correction

The query returns only three of the required five documents, adds _id and keeps extra score elements.
