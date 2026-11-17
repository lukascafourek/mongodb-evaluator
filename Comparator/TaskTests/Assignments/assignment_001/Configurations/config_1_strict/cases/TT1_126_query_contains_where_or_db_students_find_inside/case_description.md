# TT1_126

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** Query contains // $where or /* db.students.find() */ inside a comment, while the actual executed code uses a valid db.students.aggregate([...]) pipeline
- **Expected verdict:** `CORRECT`
