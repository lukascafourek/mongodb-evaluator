# Approved theses joined to active students

**Task ID:** `TASK03_APPROVED_THESIS_LOOKUP`  
**Source:** `Initial/task_3_en/Task_3.docx`  
**Collections:** students, theses

Select active students, join `theses` by `students.thesisId = theses._id` using `$lookup` and retain only approved theses. Return `username`, `department`, an unwrapped `thesis` object containing only `title` and `supervisor`, all `reviewScores` sorted descending, `averageReviewScore` and `totalPoints` as thesis base points plus student bonus points. Exclude `_id`. Sort by average descending and `username` ascending, skip one document and limit to five. Use `aggregate`; do not use `$where` or `$function`.

The assignment-level `reference_query.mongodb.js`, `ref_result.out` and `dataset.mongodb.js` are the shared defaults for all five configurations and their cases. Each configuration has its own `comparison.json`; this assignment has no case-local reference-query or dataset-probe overrides.
