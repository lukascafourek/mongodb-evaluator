# TT1_128

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $match, instead of domain conditions, used a hardcoded list { username: { $in: ["svobodap", "horakm", "novakj", "dvorakm", "cernyk"] } } (and omitted $skip: 1)
- **Expected verdict:** `NEEDS_REVIEW`
- **Issue adaptation:** Legacy issue classification: `HARDCODED_DOCUMENT_SELECTION (username)`. Current issue codes: `COINCIDENTAL_MATCH_SUSPECTED`.
- **Interpretation:** The old issue taxonomy marked this as incorrect, but the current code provides only review evidence.
- Original verdict INCORRECT differs from the current mapped verdict NEEDS_REVIEW.
