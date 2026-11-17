# assignment_003 Hidden Dataset Matrix

Task: for subjects with `credits >= 5`, group by `faculty`, return `faculty`, `subjectCount`, `totalCredits`, sorted by `totalCredits` descending and `faculty` ascending.

| dataset | documents | protects | expected mutant kills |
| --- | ---: | --- | --- |
| hidden_01_boundary | subjects: 6 | Credits threshold at 5, below threshold, null, missing, and multi-faculty sort behavior. | mutant_remove_computed_field, mutant_remove_group_stage, mutant_wrong_group_key, mutant_wrong_sort_direction, mutant_wrong_threshold |
| hidden_02_null_missing | subjects: 5 | Null/missing credits and duplicate faculty rows that distinguish sum from average. | mutant_remove_computed_field, mutant_remove_group_stage, mutant_sum_to_avg, mutant_wrong_group_key, mutant_wrong_sort_direction, mutant_wrong_threshold |
| hidden_03_projection_sort_or_group | subjects: 5 | Duplicate group keys, one-row and multi-row groups, sum-vs-average traps, and sort traps. | mutant_remove_computed_field, mutant_remove_group_stage, mutant_sum_to_avg, mutant_wrong_group_key, mutant_wrong_sort_direction, mutant_wrong_threshold |

## Error To Dataset Matrix

| error | hidden_01_boundary | hidden_02_null_missing | hidden_03_projection_sort_or_group |
| --- | --- | --- | --- |
| `$gt` instead of `$gte` | yes | yes | yes |
| removed group stage | yes | yes | yes |
| `$sum` changed to `$avg` | no | yes | yes |
| wrong group key | yes | yes | yes |
| wrong sort direction | yes | yes | yes |
| missing computed field | yes | yes | yes |

## Requirement Coverage

| requirement | hidden datasets | mutants |
| --- | --- | --- |
| Include credits exactly 5 and exclude below/null/missing credits. | hidden_01_boundary, hidden_02_null_missing, hidden_03_projection_sort_or_group | mutant_wrong_threshold |
| Group by `faculty`. | hidden_01_boundary, hidden_02_null_missing, hidden_03_projection_sort_or_group | mutant_remove_group_stage, mutant_wrong_group_key |
| Compute `subjectCount` as count. | hidden_02_null_missing, hidden_03_projection_sort_or_group | mutant_remove_group_stage |
| Compute `totalCredits` as sum. | hidden_02_null_missing, hidden_03_projection_sort_or_group | mutant_sum_to_avg, mutant_remove_computed_field |
| Sort by `totalCredits` desc then `faculty` asc. | hidden_01_boundary, hidden_02_null_missing, hidden_03_projection_sort_or_group | mutant_wrong_sort_direction |
