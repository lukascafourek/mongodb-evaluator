# TT1_053

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $match omitted condition "scores.0": { $exists: true }
- **Expected verdict:** `CORRECT`
- **Issue adaptation:** Legacy issue classification: `EXTRA_DOCUMENT`. Current issue codes: (none).

## Current-contract correction

The stored result equals the reference. The omitted nonempty-array predicate is not exposed by this window; an additional dataset is needed to test that logical difference.

The standard fixture remains `CORRECT` on its original dataset. During the regular TaskTests run, the runner automatically applies `dataset_empty_scores_probe.mongodb.js` for this case, checks the reference/student difference, restores the base dataset and then checks the stored `.out` fixture. No separate run is needed.
