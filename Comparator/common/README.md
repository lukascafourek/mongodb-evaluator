# Shared contracts

| Files | Purpose |
| --- | --- |
| `comparison_config_schema.json` | Task configuration |
| `comparator_input_schema.json`, `comparator_output_schema.json` | Input/output contracts |
| `comparison_template.json`, `preset_*.json` | Configuration templates |
| `comparison_rules.csv` | 42 rule definitions |
| `issue_coefficients.csv`, `coefficient_aggregation.csv`, `verdicts.csv` | Issue and grading policies |

Query fixtures carry standalone configurations. [Preset cases](../BasicTests/preset_cases/README.md)
test merging separately; [coverage](../BasicTests/rule_coverage_matrix.md)
maps rules to fixtures.

When required execution is unavailable, keep `EVALUATION_UNAVAILABLE` and
`executionStatus=unavailable`. The verdict is `NEEDS_REVIEW` unless an
independently proven `CONFIG_ERROR` or `INCORRECT` takes priority.

Additional evidence must be safe, linked to the original result and never
replace it.
