# TT4_017

- **Task:** `TASK04_ADVANCED_CERTIFICATION_FIND`
- **Configuration:** `config_1_strict`
- **Scenario:** In find() projection suppressed _id: 0, omitted email: 1, and in .sort({ gpa: 1 }) omitted secondary sort username: 1
- **Expected verdict:** `PARTIALLY_CORRECT`
- **Issue adaptation:** Legacy issue classification: `UNEXPECTED_ID_SUPPRESSION (_id), MISSING_FIELD (email), SECONDARY_ORDER_MISMATCH`. Current issue codes: `MISSING_FIELD`, `ORDER_MISMATCH`.

## Current-contract correction

The required _id and email are missing, with incorrect tie ordering. Missing fields are not EXTRA_FIELD.
