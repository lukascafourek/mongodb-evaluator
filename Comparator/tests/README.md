# Comparator tests

Install the [dependencies](../evaluation/README.md), then run 
```bash
python Comparator/tests/run_tests.py
```
from the repository root. The runner discovers test modules in each suite directory. Select one suite with `--suite parser|components|evaluation|runtime|tools`. JSON reports go to `Comparator/tests/logs/` or the directory supplied with `--output-dir`.
