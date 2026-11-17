# TT1_111

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** Omitted _id: 0, omitted email, flattened address object, sorted topScores ascending, and used $subtract for totalCredits
- **Expected verdict:** `PARTIALLY_CORRECT`
- **Issue adaptation:** Legacy issue classification: `EXTRA_FIELD (_id), MISSING_FIELD (email), FLATTENED_NESTED_OBJECT (address), ARRAY_ORDER_MISMATCH (topScores), WRONG_COMPUTED_VALUE (totalCredits)`. Current issue codes: `EXTRA_FIELD`, `MISSING_FIELD`, `ARRAY_ORDER_MISMATCH`, `WRONG_COMPUTED_VALUE`.
- The current expectation is justified in the correction below; the source classification is historical.

## Current-contract correction

The same students remain. Exact projection detects extra/missing fields, the score array is reversed and the secondary credit value is wrong.
