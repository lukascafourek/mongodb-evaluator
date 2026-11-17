# assignment_002 Hidden Dataset Matrix

Task: find subjects with lab teaching, project `courseCode`, `title`, `credits`, and full `schedule.labs` as `labs`, sorted by `courseCode` ascending.

| dataset | documents | protects | expected mutant kills |
| --- | ---: | --- | --- |
| hidden_01_boundary | subjects: 5 | Empty, one-item, multi-item, null, and missing lab arrays. | mutant_remove_nested_condition, mutant_remove_projection, mutant_truncate_array, mutant_wrong_array_order, mutant_wrong_nested_field |
| hidden_02_null_missing | subjects: 5 | Null/missing nested schedule and labs handling with one valid matching subject. | mutant_remove_nested_condition, mutant_remove_projection, mutant_wrong_nested_field |
| hidden_03_projection_sort_or_group | subjects: 5 | Exact projection, ascending `courseCode` order, multi-item lab arrays, and extra fields. | mutant_remove_nested_condition, mutant_remove_projection, mutant_remove_sort, mutant_truncate_array, mutant_wrong_array_order, mutant_wrong_nested_field |

## Error To Dataset Matrix

| error | hidden_01_boundary | hidden_02_null_missing | hidden_03_projection_sort_or_group |
| --- | --- | --- | --- |
| removed `schedule.labs.0` condition | yes | yes | yes |
| wrong nested path | yes | yes | yes |
| missing projection | yes | yes | yes |
| missing courseCode sort | no | no | yes |
| truncated labs array | yes | no | yes |
| reversed labs array | yes | no | yes |

## Requirement Coverage

| requirement | hidden datasets | mutants |
| --- | --- | --- |
| Include only subjects with at least one lab. | hidden_01_boundary, hidden_02_null_missing, hidden_03_projection_sort_or_group | mutant_remove_nested_condition, mutant_wrong_nested_field |
| Return exactly `courseCode`, `title`, `credits`, `labs`. | hidden_01_boundary, hidden_02_null_missing, hidden_03_projection_sort_or_group | mutant_remove_projection |
| Preserve complete `schedule.labs` array. | hidden_01_boundary, hidden_03_projection_sort_or_group | mutant_truncate_array |
| Preserve lab array order. | hidden_01_boundary, hidden_03_projection_sort_or_group | mutant_wrong_array_order |
| Sort by `courseCode` ascending. | hidden_03_projection_sort_or_group | mutant_remove_sort |
