# TT1_102

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $project omitted _id: 0 and simultaneously specified full address: 1 (also returns extra subfield address.street)
- **Expected verdict:** `PARTIALLY_CORRECT`
- **Issue adaptation:** Legacy issue classification: `EXTRA_FIELD (_id), EXTRA_NESTED_FIELD (address.street)`. Current issue codes: `EXTRA_FIELD`.
