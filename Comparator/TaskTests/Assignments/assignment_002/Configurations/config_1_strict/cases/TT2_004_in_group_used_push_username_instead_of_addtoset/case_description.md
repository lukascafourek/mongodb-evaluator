# TT2_004

- **Task:** `TASK02_COMPLETED_ENROLLMENT_GROUPS`
- **Configuration:** `config_1_strict`
- **Scenario:** In $group used $push: "$username" instead of $addToSet: "$username" for uniqueStudents
- **Expected verdict:** `PARTIALLY_CORRECT`
- **Issue adaptation:** Legacy issue classification: `PUSH_INSTEAD_OF_ADDTOSET_DUPLICATES (uniqueStudents)`. Current issue codes: `DUPLICATE_ARRAY_ITEM`.
