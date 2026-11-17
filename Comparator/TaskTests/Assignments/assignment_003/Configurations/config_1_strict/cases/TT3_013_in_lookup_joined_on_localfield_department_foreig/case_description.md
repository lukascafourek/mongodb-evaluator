# TT3_013

- **Task:** `TASK03_APPROVED_THESIS_LOOKUP`
- **Configuration:** `config_1_strict`
- **Scenario:** In $lookup joined on localField: "department", foreignField: "department" instead of thesisId -> _id
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `WRONG_LOOKUP_JOIN_KEY ($lookup)`. Current issue codes: `WRONG_DOCUMENT_SET`.
