# TT1_123

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_4_ambiguity_review`
- **Scenario:** In $project omitted username and email (Brno records collision) and simultaneously returned flat field city without flattenedMapping
- **Expected verdict:** `PARTIALLY_CORRECT`
- **Issue adaptation:** Legacy issue classification: `AMBIGUOUS_ROW_MATCH, AMBIGUOUS_FLATTENED_FIELD (city)`. Current issue codes: `MISSING_FIELD`.

## Current-contract evaluation

The duplicated Brno rows are identical and therefore exchangeable without materially different diagnostics. The projected flat `city` explicitly reads `$address.city`, so equal data in `temporaryAddress.city` does not make its source ambiguous. This profile still requires the nested `address` path, making the missing object a partial projection error rather than combined review issues.
