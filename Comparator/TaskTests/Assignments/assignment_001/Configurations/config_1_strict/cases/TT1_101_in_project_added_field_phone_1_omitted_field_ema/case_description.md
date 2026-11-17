# TT1_101

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $project added field phone: 1, omitted field email: 1, and in $sort omitted secondary sort username: 1 (Example 2 from comparator_output_examples.json)
- **Expected verdict:** `PARTIALLY_CORRECT`
- **Issue adaptation:** Legacy issue classification: `EXTRA_FIELD (phone), MISSING_FIELD (email), SECONDARY_ORDER_MISMATCH`. Current issue codes: `EXTRA_FIELD`, `MISSING_FIELD`, `ORDER_MISMATCH`.
