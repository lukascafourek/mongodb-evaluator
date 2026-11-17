# TT1_116

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $match added overly restrictive filter completedCredits: { $gt: 130 } and in $project omitted _id: 0 and email: 1
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `MISSING_DOCUMENT, EXTRA_FIELD (_id), MISSING_FIELD (email)`. Current issue codes: `MISSING_DOCUMENT`, `EXTRA_FIELD`, `MISSING_FIELD`.
