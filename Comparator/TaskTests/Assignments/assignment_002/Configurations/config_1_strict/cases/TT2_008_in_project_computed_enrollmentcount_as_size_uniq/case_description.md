# TT2_008

- **Task:** `TASK02_COMPLETED_ENROLLMENT_GROUPS`
- **Configuration:** `config_1_strict`
- **Scenario:** In $project computed enrollmentCount as $size: "$uniqueStudents" instead of { $sum: 1 } in $group (returns 2 instead of 3 for Cybernetics | Winter)
- **Expected verdict:** `PARTIALLY_CORRECT`
- **Issue adaptation:** Legacy issue classification: `WRONG_COMPUTED_VALUE (enrollmentCount)`. Current issue codes: `WRONG_COMPUTED_VALUE`.
