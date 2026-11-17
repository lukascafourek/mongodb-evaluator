# TT2_011

- **Task:** `TASK02_COMPLETED_ENROLLMENT_GROUPS`
- **Configuration:** `config_1_strict`
- **Scenario:** Placed "enrollments.completed": true in the first $match before $unwind: "$enrollments" (and omitted post-unwind $match)
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `PRE_UNWIND_ARRAY_FILTER_ERROR`. Current issue codes: `WRONG_DOCUMENT_SET`.
