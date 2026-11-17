# TT4_019

- **Task:** `TASK04_ADVANCED_CERTIFICATION_FIND`
- **Configuration:** `config_1_strict`
- **Scenario:** Wrote certifications filter without $elemMatch, suppressed _id: 0 in projection, and omitted secondary sort username: 1
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `MISSING_ELEMMATCH_ARRAY_FILTER (certifications), EXTRA_DOCUMENT (veselal), MISSING_DOCUMENT (dvorakm), UNEXPECTED_ID_SUPPRESSION (_id), SECONDARY_ORDER_MISMATCH`. Current issue codes: `WRONG_DOCUMENT_SET`, `EXTRA_DOCUMENT`, `MISSING_DOCUMENT`, `MISSING_FIELD`, `ORDER_MISMATCH`.

## Current-contract evaluation

The absent `$elemMatch` admits a wrong student and displaces a required one in the limited result. Suppressing the task-required `_id` is `MISSING_FIELD` (weight 0.5), not `EXTRA_FIELD`. The missing secondary username sort remains an ordering defect; the severe document-set issue determines the final weight.
