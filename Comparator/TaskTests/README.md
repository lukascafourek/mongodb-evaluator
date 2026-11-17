# TaskTests

200 cases across four assignments (130/25/25/20).
Each assignment has five configurations.

- Assignment: `task.md`, `dataset.mongodb.js`, reference query/result.
- Configuration: `Configurations/config_*/comparison.json`.
- Case: student query/result, `expected.json`, provenance and description.

Case-level configuration or reference overrides the assignment/profile default.
A successful overridden reference has its own `ref_result.out`; expected
reference failures are declared in provenance. The [manifest](manifest.json)
lists the seven cases with local exceptions.

`TT1_053` and `TT1_054` require dataset probes with cleanup.
