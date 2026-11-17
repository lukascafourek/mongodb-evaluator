# TT2_002

- **Task:** `TASK02_COMPLETED_ENROLLMENT_GROUPS`
- **Configuration:** `config_1_strict`
- **Scenario:** Combined both filters into a single $match: { studyProgram: "Master", "enrollments.completed": true } placed after $unwind
- **Expected verdict:** `CORRECT`
