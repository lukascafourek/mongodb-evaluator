# TT2_022

- **Task:** `TASK02_COMPLETED_ENROLLMENT_GROUPS`
- **Configuration:** `config_1_strict`
- **Scenario:** In $group used $push instead of $addToSet for uniqueStudents, in $project flattened creditSummary, and omitted $limit: 4
- **Expected verdict:** `PARTIALLY_CORRECT`
- **Issue adaptation:** Legacy issue classification: `PUSH_INSTEAD_OF_ADDTOSET_DUPLICATES (uniqueStudents), FLATTENED_NESTED_OBJECT (creditSummary), MISSING_LIMIT`. Current issue codes: `DUPLICATE_ARRAY_ITEM`, `MISSING_FIELD`, `EXTRA_FIELD`, `MISSING_REQUIRED_LIMIT`.
- The current expectation is justified in the correction below; the source classification is historical.

## Current-contract correction

Duplicate student names, flattened creditSummary and an omitted required limit are separate partial findings.
