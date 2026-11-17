# Completed course enrollments grouped by department and semester

**Task ID:** `TASK02_COMPLETED_ENROLLMENT_GROUPS`  
**Source:** `Initial/task_2_en/Task_2.docx`  
**Collections:** students

Select Master's students, unwind `enrollments` and retain only completed enrollments. Group by `department` and `enrollments.semester`. Return the group fields without `_id`, a `creditSummary` containing total and maximum course credits, alphabetically sorted distinct `uniqueStudents`, mean `averageGrade` and `enrollmentCount`. Sort by `averageGrade`, `department` and `semester` ascending, and return four groups. Use `aggregate` with `$unwind` and `$group`; do not use `$where` or `$function`.

The assignment-level `reference_query.mongodb.js`, `ref_result.out` and `dataset.mongodb.js` are the shared defaults for all five configurations and their cases. Each configuration has its own `comparison.json`; this assignment has no case-local reference-query or dataset-probe overrides.
