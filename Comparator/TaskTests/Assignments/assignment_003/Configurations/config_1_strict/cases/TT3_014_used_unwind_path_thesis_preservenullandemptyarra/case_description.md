# TT3_014

- **Task:** `TASK03_APPROVED_THESIS_LOOKUP`
- **Configuration:** `config_1_strict`
- **Scenario:** Used $unwind: { path: "$thesis", preserveNullAndEmptyArrays: true } and omitted filter on thesis.status: "approved" (with $limit: 10)
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `UNMATCHED_JOIN_DOCUMENT_INCLUDED (urbanece), EXTRA_DOCUMENT (pokornat)`. Current issue codes: `WRONG_DOCUMENT_SET`, `EXTRA_DOCUMENT`.
