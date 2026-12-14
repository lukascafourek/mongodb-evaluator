# TaskTests

200 cases across four assignments (130/25/25/20). Each assignment has five configurations.

- Assignment: `task.md`, `dataset.mongodb.js`, reference query/result.
- Configuration: `Configurations/config_*/comparison.json`.
- Case: student query/result, `expected.json`, provenance and description.

Assignment 001 also provides a [dataset probe](Assignments/assignment_001/dataset_empty_scores_probe.mongodb.js) for empty scores.

Case-level configuration or reference overrides the assignment/profile default. A successful overridden reference has its own `ref_result.out`. Expected reference failures are declared in provenance.
