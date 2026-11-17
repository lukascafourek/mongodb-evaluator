# TT1_127

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $project, instead of computing { $avg: "$scores" }, hardcoded constants / $switch literals (86.25, 85.0, 80.5, 78.33) were assigned to averageScore
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `HARDCODED_COMPUTED_VALUE (averageScore)`. Current issue codes: `COMPUTATION_REQUIREMENT_NOT_MET`.
