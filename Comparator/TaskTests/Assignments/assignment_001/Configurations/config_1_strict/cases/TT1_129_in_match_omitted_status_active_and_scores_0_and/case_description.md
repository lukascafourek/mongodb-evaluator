# TT1_129

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $match omitted status: "active" and "scores.0" and instead filtered by completedCredits: { $gte: 70, $lte: 140 }, which coincidentally returns the same 5 students
- **Expected verdict:** `NEEDS_REVIEW`
- **Issue adaptation:** Legacy issue classification: `COINCIDENTAL_MATCH_SUSPECTED ($match)`. Current issue codes: `COINCIDENTAL_MATCH_SUSPECTED`.
- **Interpretation:** The old issue taxonomy marked this as incorrect, but the current code provides only review evidence.
- Original verdict INCORRECT differs from the current mapped verdict NEEDS_REVIEW.
