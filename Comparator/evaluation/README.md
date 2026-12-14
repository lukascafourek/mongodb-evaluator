# Evaluation

Run from the repository root. CI uses Python 3.14 and Node.js 22.

```sh
npm ci --prefix Comparator
python -m pip install -r Comparator/requirements.txt
python -m Comparator.evaluation Comparator/BasicTests/cases/TC01_F1_correct_exact_reference_shape
python -m Comparator.evaluation --all --output results/all-supported.json
python -m Comparator.tools.prototype_result_check --report results/all-supported.json --all-supported
```

Use a new `--output` path or omit it to save reports in `Comparator/evaluation/logs/`. Exit 0 means every requested case received a grade. Exit 2 indicates unsupported cases or run errors. Use the [checker](../tools/README.md) to verify grades.

The default batch uses [stored results](../BasicTests/README.md). [Live mode](../runtime/README.md) requires Docker. Invalid configurations receive `CONFIG_ERROR` before execution.

## Code

- [Coordinator](coordinator.py) and [comparison dispatch](comparison/dispatch.py)
- [Grouped metrics](comparison/groups.py) and [document rows](comparison/rows.py)
- [Grading](grading.py) and [issue coefficients](../common/issue_coefficients.csv)

For another database, pass `--backend my_package.adapter`. See the [built-in adapter](adapters/basic_tests.py) and [typed result model](../values.py).
