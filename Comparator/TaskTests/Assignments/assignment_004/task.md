# Active students with an advanced certification using find

**Task ID:** `TASK04_ADVANCED_CERTIFICATION_FIND`  
**Source:** `Initial/task_4_en/Task_4.docx`  
**Collections:** students

Use `find` to select active students with `gpa <= 2.0` and a *single* certification meeting both `level = Advanced` and `score >= 85` via `$elemMatch`. Return `_id`, `username`, `email`, `department`, `gpa`, `contact.city`, `contact.zip` and only the last two `examScores`. Sort by `gpa` and then `username` ascending, skip one document and limit to four. Do not use `aggregate` or `$where`.

The assignment-level `reference_query.mongodb.js`, `ref_result.out` and `dataset.mongodb.js` are the shared defaults for all five configurations and their cases. Each configuration has its own `comparison.json`; this assignment has no case-local reference-query or dataset-probe overrides.
