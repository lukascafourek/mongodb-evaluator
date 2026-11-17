# Active students, score statistics and sorted window

**Task ID:** `TASK01_ACTIVE_STUDENT_SCORES`  
**Source:** `Initial/task_1_en/Task_1.docx`  
**Collections:** students

Select active students with a nonempty `scores` array. Return `username`, `email`, an `address` object containing only `city` and `zip`, the three highest `topScores` in descending order, `averageScore` over all scores and `totalCredits` as `completedCredits + extraCredits`. Exclude `_id`. Sort by `averageScore` descending and `username` ascending, skip one document and limit the result to five. Use `aggregate`; do not use `$where`.

The assignment-level `reference_query.mongodb.js`, `ref_result.out` and `dataset.mongodb.js` provide the default reference, expected reference result and dataset across all five configurations. Cases `TT1_069`, `TT1_096` and `TT1_097` supply their own reference queries; the first two intentionally fail during execution and `TT1_097` supplies its own `ref_result.out`. Cases `TT1_070` and `TT1_096`–`TT1_100` override the shared configuration.

For `TT1_053` and `TT1_054`, the TaskTests runner also automatically applies `dataset_empty_scores_probe.mongodb.js` during the normal batch, checks the reference/student difference and restores `dataset.mongodb.js` before verifying the stored baseline result and proceeding to other cases.
