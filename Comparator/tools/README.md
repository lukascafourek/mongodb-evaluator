# Comparator grade checker

Run from the repository root.

```sh
python -m Comparator.evaluation --all --output results/all-supported.json
python Comparator/tools/prototype_result_check.py --report results/all-supported.json
```

Use `--report` for a single or batch evaluation, with stored results or live MongoDB. The checker compares each recorded grade with its case's `expected.json`. Add `--all-supported` to require the exact set of supported evaluator cases, as in CI. Use `--results-dir DIR` to check the entire selection against separate `<case_id>.json` files. Missing grades are recorded as `NOT_RUN`. Each check writes one timestamped JSON file in `Comparator/tools/logs/`, or a new file specified by `--output`.
