# TT2_003

- **Task:** `TASK02_COMPLETED_ENROLLMENT_GROUPS`
- **Configuration:** `config_1_strict`
- **Scenario:** In $project omitted _id: 0 and top-level department/semester extraction (composite key left inside _id: { department, semester })
- **Expected verdict:** `PARTIALLY_CORRECT`
- **Issue adaptation:** Legacy issue classification: `UNFLATTENED_GROUP_KEY (_id)`. Current issue codes: `MISSING_FIELD`, `EXTRA_FIELD`.
- The current expectation is justified in the correction below; the source classification is historical.

## Current-contract correction

Required department and semester fields are missing at the root; the composite _id is extra. Grouping itself remains unchanged.
