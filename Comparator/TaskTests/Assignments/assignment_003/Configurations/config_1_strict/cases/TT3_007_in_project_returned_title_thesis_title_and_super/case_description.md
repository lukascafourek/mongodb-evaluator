# TT3_007

- **Task:** `TASK03_APPROVED_THESIS_LOOKUP`
- **Configuration:** `config_1_strict`
- **Scenario:** In $project returned title: "$thesis.title" and supervisor: "$thesis.supervisor" as flat root fields instead of nested object thesis
- **Expected verdict:** `PARTIALLY_CORRECT`
- **Issue adaptation:** Legacy issue classification: `FLATTENED_NESTED_OBJECT (thesis)`. Current issue codes: `MISSING_FIELD`, `EXTRA_FIELD`.
- The current expectation is justified in the correction below; the source classification is historical.

## Current-contract correction

thesis is missing and title/supervisor are extra root fields while flattening is disabled.
