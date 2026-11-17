# TT3_012

- **Task:** `TASK03_APPROVED_THESIS_LOOKUP`
- **Configuration:** `config_1_strict`
- **Scenario:** In $lookup used foreignField: "thesisCode" instead of foreignField: "_id" (all joins fail and query returns empty result [])
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `WRONG_LOOKUP_JOIN_KEY ($lookup.foreignField), EMPTY_RESULT`. Current issue codes: `WRONG_DOCUMENT_SET`, `MISSING_DOCUMENT`.
