# TT1_052

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $match omitted condition status: "active"
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `EXTRA_DOCUMENT`. Current issue codes: `EXTRA_DOCUMENT`, `MISSING_DOCUMENT`.

## Current-contract evaluation

This query, result and effective configuration are identical to `TT1_115`. Inactive `malyp` enters the five-row window and the expected `cernyk` is pushed out; both `EXTRA_DOCUMENT` and `MISSING_DOCUMENT` are warranted. The historical row 52 listed only the former, but the current rule R18 reports both effects consistently.
