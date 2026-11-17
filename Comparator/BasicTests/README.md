# BasicTests

This directory contains MongoDB comparison test cases, shared test data, and supporting fixtures.

## Structure

- `dataset/`: shared MongoDB dataset.
- `cases/`: 352 query test cases, including cases with prepared results.
- [preset_cases/](preset_cases/README.md): configuration resolution tests.
- [contract_cases/](contract_cases/README.md): output validation tests.
- [protocol_cases/](protocol_cases/README.md): input and execution protocol tests.
- `manifest.json` and `test_cases_index.csv`: test case inventory.
- `rule_coverage_matrix.csv` ([Markdown](rule_coverage_matrix.md)): mapping between rules and test cases.

Query test cases contain configurations, reference and student queries, results, expected evaluations, and provenance information. Prepared results must not be treated as fresh database executions.

## First prototype

[prototype_selection.csv](prototype_selection.csv) defines 196 required acceptance cases:

| Suite | Cases |
| --- | ---: |
| Tests | 40 |
| Tests2 | 69 |
| Tests3 | 31 |
| Tests4 | 27 |
| Tests5 | 29 |
| **Total** | **196** |

Of these, 193 require actual reference and student query execution on the shared dataset. The remaining three verify rejection of invalid stored outputs. The selection covers parts of 34 rules and 30 issue codes, but not all their variants.

The first stage also plans 12 separate component and protocol cases: three preset, five output contract, and four input protocol cases. These will be tested as the corresponding comparator components are implemented. They are not included in `prototype_selection.csv`.

The current parser tests verify source query analysis and stored result parsing. Passing them does not establish correct comparator verdicts, weights, or diagnostics. All 196 acceptance cases must be verified independently once the corresponding comparator functionality is implemented.

Other existing test cases remain in the full catalog for later development.
