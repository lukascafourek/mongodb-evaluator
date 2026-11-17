# TT3_004

- **Task:** `TASK03_APPROVED_THESIS_LOOKUP`
- **Configuration:** `config_1_strict`
- **Scenario:** Omitted $unwind: "$thesis" (and used $first only for scalar calculations), leaving thesis as a 1-element array [{ title, supervisor }]
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `LOOKUP_ARRAY_NOT_UNWRAPPED (thesis)`. Current issue codes: `WRONG_FIELD_VALUE`.
- The current expectation is justified in the correction below; the source classification is historical.

## Current-contract correction

thesis has array type instead of the required object; this profile does not enable single-element object-array normalization.
