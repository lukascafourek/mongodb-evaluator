# TT3_024

- **Task:** `TASK03_APPROVED_THESIS_LOOKUP`
- **Configuration:** `config_1_strict`
- **Scenario:** Omitted filter "thesis.status": "approved", left thesis as a 1-element array, and omitted _id: 0 in $project
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `EXTRA_DOCUMENT, MISSING_DOCUMENT, LOOKUP_ARRAY_NOT_UNWRAPPED (thesis), EXTRA_FIELD (_id)`. Current issue codes: `EXTRA_DOCUMENT`, `MISSING_DOCUMENT`, `WRONG_FIELD_VALUE`, `EXTRA_FIELD`.

## Current-contract correction

The omitted approval filter changes membership. thesis has the wrong nested type and _id is extra.
