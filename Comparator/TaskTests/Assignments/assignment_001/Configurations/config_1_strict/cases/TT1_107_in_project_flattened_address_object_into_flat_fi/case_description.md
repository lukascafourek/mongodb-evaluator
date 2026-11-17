# TT1_107

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $project flattened address object into flat fields city and zip and in $sort reversed primary sort to { averageScore: 1, username: 1 }
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `FLATTENED_NESTED_OBJECT (address), ORDER_MISMATCH`. Current issue codes: `WRONG_DOCUMENT_SET`, `MISSING_FIELD`, `EXTRA_FIELD`.
- The current expectation is justified in the correction below; the source classification is historical.

## Current-contract correction

The reversed sort changes the selected window. Flattening address also violates exact projection.
