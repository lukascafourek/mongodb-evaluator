# TT2_023

- **Task:** `TASK02_COMPLETED_ENROLLMENT_GROUPS`
- **Configuration:** `config_1_strict`
- **Scenario:** Left composite key in _id, computed enrollmentCount as $size: "$uniqueStudents", and omitted secondary tie-breaker sort
- **Expected verdict:** `PARTIALLY_CORRECT`
- **Issue adaptation:** Legacy issue classification: `UNFLATTENED_GROUP_KEY (_id), WRONG_COMPUTED_VALUE (enrollmentCount), SECONDARY_ORDER_MISMATCH`. Current issue codes: `MISSING_FIELD`, `EXTRA_FIELD`, `WRONG_COMPUTED_VALUE`, `ORDER_MISMATCH`.
- The current expectation is justified in the correction below; the source classification is historical.

## Current-contract correction

The group identifiers remain inside _id, the secondary count is wrong and tie ordering differs.
