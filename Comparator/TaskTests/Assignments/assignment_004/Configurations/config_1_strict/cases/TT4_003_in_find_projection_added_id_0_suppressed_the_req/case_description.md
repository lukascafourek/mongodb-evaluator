# TT4_003

- **Task:** `TASK04_ADVANCED_CERTIFICATION_FIND`
- **Configuration:** `config_1_strict`
- **Scenario:** In find() projection added _id: 0 (suppressed the required native _id field; documents matched via unique username)
- **Expected verdict:** `PARTIALLY_CORRECT`
- **Issue adaptation:** Legacy issue classification: `UNEXPECTED_ID_SUPPRESSION (_id)`. Current issue codes: `MISSING_FIELD`.

## Current-contract correction

The required _id is absent; this is MISSING_FIELD, not EXTRA_FIELD.
