# HiddenTests

Seven assignment packages contain a visible seed, three prepared hidden datasets,
a reference query, configuration, alternative submissions and mutants.
These datasets are not dynamically generated.

| Assignment | Focus |
| --- | --- |
| 001 | Filtering, projection and sorting |
| 002 | Nested arrays and sorting |
| 003 | Grouping, aggregation and thresholds |
| 004 | Required aggregation command |
| 005 | Forbidden find command |
| 006 | Unordered limit |
| 007 | Nested/flattened presentation |

`dataset_coverage_index.csv` and `mutant_coverage_index.csv` retain source coverage
and historical mutant classifications. Equivalent mutants need not be rejected.
These classifications are not stored query outputs or comparator verdicts.

Without independently reviewed expected outputs, successful execution alone
is not a verified result.
