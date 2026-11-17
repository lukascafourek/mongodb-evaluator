# TC4_050_second_dataset_exposes_overfitting

Task: RULE_MULTI_DATASET

A score-equals-80 filter agrees with score-at-least-50 in view A, but misses the qualifying 93-point enrollment in view B. Both views must satisfy the task.

Views A and B select different real enrollments of the same student from the shared database. Both results deliberately use the same student identifier, so document matching must remain scoped to datasetId. The rows field holds each view’s result, including an empty list. The evaluation block compares both views separately and requires success for all of them; this does not add tasks to HiddenTests.

Expected verdict: `INCORRECT`
