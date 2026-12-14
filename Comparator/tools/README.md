# Comparator tools

Run from the repository root. Choose new report paths on each run.

```sh
python -m Comparator.evaluation --all --output results/all-supported.json
python -m Comparator.tools.prototype_result_check --report results/all-supported.json --all-supported
```

Use `--all-supported` for a complete report (196 stored or 193 live cases). Omit it for partial reports. Use `--results-dir DIR` to check separate `<case_id>.json` files against the entire selection.

Logs go to `Comparator/tools/logs/` or the file specified by `--output`.

| Exit | Meaning |
| --- | --- |
| 0 | All grades match |
| 1 | Mismatch or invalid JSON |
| 2 | Input or usage error |
| 3 | Missing grades or runtime error without a mismatch |

See [regenerating MQL expressions](../parsing/README.md#regenerating-mql-expressions) for the YAML catalogue generator.
