# TT1_124

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $project omitted _id: 0, omitted unique fields username and email (Brno records collision), and omitted $slice on topScores
- **Expected verdict:** `NEEDS_REVIEW`
- **Issue adaptation:** Legacy issue classification: `AMBIGUOUS_ROW_MATCH, MISSING_KEY_FIELD (username), MISSING_FIELD (email), EXTRA_FIELD (_id), EXTRA_ARRAY_ELEMENT (topScores)`. Current issue codes: `AMBIGUOUS_ROW_MATCH`.
