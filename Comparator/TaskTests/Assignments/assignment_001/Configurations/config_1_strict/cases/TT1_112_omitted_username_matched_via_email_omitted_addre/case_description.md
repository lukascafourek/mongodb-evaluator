# TT1_112

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** Omitted username (matched via email), omitted address object, used $subtract for totalCredits, reversed $sort, and omitted $limit
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `MISSING_KEY_FIELD (username), MISSING_FIELD (address), WRONG_COMPUTED_VALUE (totalCredits), ORDER_MISMATCH, MISSING_LIMIT`. Current issue codes: `WRONG_DOCUMENT_SET`, `MISSING_FIELD`, `WRONG_COMPUTED_VALUE`.

## Current-contract correction

The reversed sort and shorter window select different students. Missing ordinary fields and the secondary credit calculation are additional findings.
