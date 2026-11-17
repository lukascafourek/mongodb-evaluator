# TT1_093

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_4_ambiguity_review`
- **Scenario:** In $project returned flat field city without defined flattenedMapping (data contains both address.city and temporaryAddress.city)
- **Expected verdict:** `PARTIALLY_CORRECT`
- **Issue adaptation:** Legacy issue classification: `AMBIGUOUS_FLATTENED_FIELD (city)`. Current issue codes: `MISSING_FIELD`.

## Current-contract evaluation

The flat `city` is explicitly computed from `$address.city`; a coincident alternative source value does not make the mapping ambiguous. The relaxed profile still requires an exact nested `address` path containing `city` and `zip`. Because the query returns neither nested leaf, `MISSING_FIELD` applies instead of review.
