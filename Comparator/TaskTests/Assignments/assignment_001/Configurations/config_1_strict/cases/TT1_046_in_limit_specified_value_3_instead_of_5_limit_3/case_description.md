# TT1_046

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $limit specified value 3 instead of 5 ({ $limit: 3 })
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `EXTRA_LIMIT`. Current issue codes: `MISSING_DOCUMENT`.
- The current expectation is justified in the correction below; the source classification is historical.

## Current-contract correction

The required five-row window contains only three rows. This is a required-window mismatch, not a top-level shape change.
