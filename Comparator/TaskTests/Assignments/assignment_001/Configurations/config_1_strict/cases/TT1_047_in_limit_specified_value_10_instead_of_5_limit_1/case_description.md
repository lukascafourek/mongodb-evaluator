# TT1_047

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $limit specified value 10 instead of 5 ({ $limit: 10 })
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `WRONG_LIMIT_VALUE`. Current issue codes: `EXTRA_DOCUMENT`.
- The current expectation is justified in the correction below; the source classification is historical.

## Current-contract correction

The query exceeds the required five-row window.
