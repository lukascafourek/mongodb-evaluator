# TT2_012

- **Task:** `TASK02_COMPLETED_ENROLLMENT_GROUPS`
- **Configuration:** `config_1_strict`
- **Scenario:** In $group grouped only by _id: "$department" instead of composite key { department: "$department", semester: "$enrollments.semester" }
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `PARTIAL_GROUP_KEY (_id)`. Current issue codes: `WRONG_GROUPING`.
