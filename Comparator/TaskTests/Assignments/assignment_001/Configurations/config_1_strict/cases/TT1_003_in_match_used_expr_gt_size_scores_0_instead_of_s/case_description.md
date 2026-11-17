# TT1_003

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** In $match used $expr: { $gt: [{ $size: "$scores" }, 0] } instead of "scores.0": { $exists: true }
- **Expected verdict:** `CORRECT`
