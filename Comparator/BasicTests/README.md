# BasicTests

`cases/` contains 352 comparison cases. See [the inventory](test_cases_index.csv), [manifest](manifest.json) and [rule coverage](rule_coverage_matrix.md). Cases include queries, configuration, provenance, stored results and expected grades. [dataset/](dataset/) holds the shared seed.

## First prototype

[The selection](prototype_selection.csv) contains 196 required cases across Tests (40), Tests2 (69), Tests3 (31), Tests4 (27) and Tests5 (29). It covers parts of 34 rules and 30 issue codes.

The [adapter](../evaluation/adapters/supported.py) uses `acceptance_mode` to select all 196 stored cases or 193 live cases. Three malformed-output contracts run only with stored files.

There are also three [preset](preset_cases/README.md), five [output contract](contract_cases/README.md) and four [input protocol](protocol_cases/README.md) fixtures.
