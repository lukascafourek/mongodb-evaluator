# TT2_006

- **Task:** `TASK02_COMPLETED_ENROLLMENT_GROUPS`
- **Configuration:** `config_1_strict`
- **Scenario:** In $project returned totalCredits and maxCourseCredits as flat root fields instead of nested object creditSummary
- **Expected verdict:** `PARTIALLY_CORRECT`
- **Issue adaptation:** Legacy issue classification: `FLATTENED_NESTED_OBJECT (creditSummary)`. Current issue codes: `MISSING_FIELD`, `EXTRA_FIELD`.
- The current expectation is justified in the correction below; the source classification is historical.

## Current-contract correction

creditSummary is absent and its values are returned as extra root fields while flattening is disabled.
