# TT1_020

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $project returned flat fields city: "$address.city" and zip: "$address.zip" instead of address object
- **Expected verdict:** `PARTIALLY_CORRECT`
- **Issue adaptation:** Legacy issue classification: `FLATTENED_NESTED_OBJECT (address)`. Current issue codes: `MISSING_FIELD`, `EXTRA_FIELD`.
- The current expectation is justified in the correction below; the source classification is historical.

## Current-contract correction

With flattening disabled, address is missing and city/zip are extra. The document root remains an object.
