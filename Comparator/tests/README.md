# Comparator tests

Install the [dependencies](../evaluation/README.md). Run from the repository root.

```sh
python Comparator/tests/run_tests.py
python Comparator/tests/run_tests.py --suite evaluation
python Comparator/tests/run_tests.py --suite runtime --shared-containers
```

By default, the runner discovers all five suites. Select one with `--suite parser|components|evaluation|runtime|tools`. The last command enables [Docker tests](../runtime/README.md) with a shared container pair.

JSON reports go to `Comparator/tests/logs/` or `--output-dir`. Use the [grade checker](../tools/README.md) to compare grades with `expected.json`.
