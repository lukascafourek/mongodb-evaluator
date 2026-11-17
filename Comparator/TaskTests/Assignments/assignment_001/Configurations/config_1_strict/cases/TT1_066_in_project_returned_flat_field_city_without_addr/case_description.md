# TT1_066

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $project returned flat field city without address object for a student with identical address.city and temporaryAddress.city
- **Expected verdict:** `PARTIALLY_CORRECT`
- **Issue adaptation:** Legacy issue classification: `AMBIGUOUS_FLATTENED_FIELD (city)`. Current issue codes: `MISSING_FIELD`, `EXTRA_FIELD`.

## Current-contract evaluation

The flat `city` is explicitly computed from `$address.city`; the dataset's coincident `temporaryAddress.city` value does not create competing mappings. The strict projection instead detects the missing nested `address` and the unexpected flat `city` field. The legacy `AMBIGUOUS_FLATTENED_FIELD` scenario is not supported by R20 on this query.
