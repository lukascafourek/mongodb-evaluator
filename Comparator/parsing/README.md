# Python Parsers

This package contains two independent parsers:

- `results.py`: parses JSON/EJSON results into typed values defined in `model.py`.
- `queries.py`: performs restricted structural analysis of MongoDB JavaScript queries.

## Usage

The result parser provides `parse_value()` and `parse_result()`. It preserves numeric precision, supported BSON types, nested structures, and the distinction between missing fields and `null`.

The result shape (`rows`, `document`, or `scalar`) must be supplied explicitly. JSON/EJSON formats are also selected explicitly. Invalid inputs raise `ResultParseError`.

The query parser provides `analyze_query()`. It supports direct `find`, `findOne`, `countDocuments`, and `aggregate` calls, selected aggregation stages, and supported `sort`, `skip`, and `limit` operations.

Tree-sitter provides the JavaScript syntax tree. The custom parser logic extracts supported MongoDB commands, literal arguments, source positions, and analysis limitations. Command presence returns `True`, `False`, or `None` (unknown). Unsupported syntax can leave the analysis incomplete without being a syntax error.

Value-origin analysis (`fieldLineage`) is not yet implemented. Selected checks will be added as the parser is integrated with the adapters and comparison logic, based on the evidence required by the first prototype. General JavaScript analysis is outside the initial scope.

Input limits are 4 MB and depth 100 for results, and 200 KB for source queries.

## Tests

Install dependencies and run tests from the repository root:

```sh
python -m pip install -r Comparator/requirements.txt
python Comparator/tests/run_parser_tests.py
```

The test suite contains 27 test methods. Fixture checks cover 392 source queries (361 structurally complete, 28 expected incomplete, and 3 syntax errors) and 392 stored results (389 valid and 3 malformed).

Each run creates a timestamped JSON file in `Comparator/tests/logs/` (ignored by Git).
It records method and subtest results, failing assertions and tracebacks, Python/dependency versions,
and the Git revision. Use `--output-dir PATH` to save logs elsewhere.

The fixture selection is defined in [prototype_selection.csv](../BasicTests/prototype_selection.csv).

These tests verify parser behavior only.
