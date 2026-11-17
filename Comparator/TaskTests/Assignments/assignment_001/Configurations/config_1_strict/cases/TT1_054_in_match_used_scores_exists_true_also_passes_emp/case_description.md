# TT1_054

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $match used scores: { $exists: true } (also passes empty array scores: [])
- **Expected verdict:** `CORRECT`
- **Issue adaptation:** Legacy issue classification: `INEFFECTIVE_ARRAY_FILTER, EXTRA_DOCUMENT`. Current issue codes: (none).

## Current-contract correction

The stored result equals the reference. Allowing empty scores does not change this window; there is no demonstrated extra document on these data.

The standard fixture remains `CORRECT` on its original dataset. During the regular TaskTests run, the runner automatically applies `dataset_empty_scores_probe.mongodb.js` for this case, checks the reference/student difference, restores the base dataset and then checks the stored `.out` fixture. No separate run is needed.
