# TT2_024

- **Task:** `TASK02_COMPLETED_ENROLLMENT_GROUPS`
- **Configuration:** `config_1_strict`
- **Scenario:** Placed "enrollments.completed": true before $unwind, used $push instead of $addToSet for uniqueStudents, and omitted $limit: 4
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `PRE_UNWIND_ARRAY_FILTER_ERROR, PUSH_INSTEAD_OF_ADDTOSET_DUPLICATES (uniqueStudents), MISSING_LIMIT`. Current issue codes: `WRONG_DOCUMENT_SET`, `DUPLICATE_ARRAY_ITEM`, `MISSING_REQUIRED_LIMIT`.
