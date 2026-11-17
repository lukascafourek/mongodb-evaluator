# Output contract cases

These cases validate a **candidate comparator output**, not a MongoDB student query. Each folder contains:

- `candidate_output.json`: the output under validation.
- `expected.json`: expected schema validity, semantic validity and violations.
- `case_description.md`: concise intent and expected validity.

The `configurationProvenance.preset` string inside a candidate output is an output field under validation, not a preset loaded from `common/`.
