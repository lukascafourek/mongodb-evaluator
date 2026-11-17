# TT4_018

- **Task:** `TASK04_ADVANCED_CERTIFICATION_FIND`
- **Configuration:** `config_1_strict`
- **Scenario:** Used exclusion projection (leaving contact.office), omitted $slice: -2 on examScores, and omitted .limit(4)
- **Expected verdict:** `PARTIALLY_CORRECT`
- **Issue adaptation:** Legacy issue classification: `FIND_PROJECTION_EXCLUSION_INSTEAD_OF_INCLUSION (contact.office), EXTRA_ARRAY_ELEMENT (examScores), MISSING_LIMIT`. Current issue codes: `EXTRA_FIELD`, `EXTRA_ARRAY_ITEM`, `MISSING_REQUIRED_LIMIT`.

## Current-contract correction

Removed examScores:1 from the exclusion projection. The field is retained by exclusion semantics; mixing inclusion and exclusion was invalid. Output is the selected source documents minus the three excluded fields.
