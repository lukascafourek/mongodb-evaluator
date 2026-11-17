# assignment_001 Hidden Dataset Matrix

Task: find students with `score >= 90`, return only `name`, `email`, `score`, sorted by `score` descending.

| dataset | documents | protects | expected mutant kills |
| --- | ---: | --- | --- |
| hidden_01_boundary | students: 6 | Boundary behavior for 89, 90, 91, null, and missing score; also catches missing sort. | mutant_gte_to_gt, mutant_remove_filter, mutant_remove_projection, mutant_remove_sort, mutant_wrong_field |
| hidden_02_null_missing | students: 5 | Null, missing, low, and non-numeric score rows must not be returned. | mutant_remove_filter, mutant_remove_projection, mutant_wrong_field |
| hidden_03_projection_sort | students: 5 | Exact projection with extra fields and descending score order independent of insertion order. | mutant_gte_to_gt, mutant_remove_filter, mutant_remove_projection, mutant_remove_sort, mutant_wrong_field |

## Error To Dataset Matrix

| error | hidden_01_boundary | hidden_02_null_missing | hidden_03_projection_sort |
| --- | --- | --- | --- |
| `$gt` instead of `$gte` | yes | no | yes |
| removed score filter | yes | yes | yes |
| wrong field `points` | yes | yes | yes |
| missing projection | yes | yes | yes |
| missing descending sort | yes | no | yes |

## Requirement Coverage

| requirement | hidden datasets | mutants |
| --- | --- | --- |
| Include students with score exactly 90. | hidden_01_boundary, hidden_03_projection_sort | mutant_gte_to_gt |
| Exclude below-threshold, null, missing, and non-numeric scores. | hidden_01_boundary, hidden_02_null_missing, hidden_03_projection_sort | mutant_remove_filter, mutant_wrong_field |
| Return exactly `name`, `email`, `score`. | hidden_01_boundary, hidden_02_null_missing, hidden_03_projection_sort | mutant_remove_projection |
| Sort by score descending. | hidden_01_boundary, hidden_03_projection_sort | mutant_remove_sort |
