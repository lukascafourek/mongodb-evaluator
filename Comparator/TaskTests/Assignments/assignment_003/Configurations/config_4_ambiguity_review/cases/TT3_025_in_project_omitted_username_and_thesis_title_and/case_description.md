# TT3_025

- **Task:** `TASK03_APPROVED_THESIS_LOOKUP`
- **Configuration:** `config_4_ambiguity_review`
- **Scenario:** In $project omitted username and thesis.title, and returned flat field department without flattenedMapping (collides between students and theses)
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `AMBIGUOUS_ROW_MATCH, AMBIGUOUS_FLATTENED_FIELD (department)`. Current issue codes: `WRONG_FIELD_VALUE`, `MISSING_FIELD`.

## Current-contract evaluation

The query explicitly projects `department` from `$thesis.department`, not from the student's `department`. On this dataset at least one visible department is consequently wrong. The nested `thesis` path still requires `title`, which is omitted. Identical Cybernetics rows remain exchangeable under R20, and an explicit source field does not establish material field-mapping ambiguity.
