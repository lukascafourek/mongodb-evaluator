# Evaluation

Use Node.js 22 or later. From the repository root:

```sh
npm ci --prefix Comparator
python -m pip install -r Comparator/requirements.txt
python -m Comparator.evaluation Comparator/BasicTests/cases/TC01_F1_correct_exact_reference_shape
python -m Comparator.evaluation --all --output results/all-supported.json
```

The CLI uses stored results by default and saves a JSON report in `Comparator/evaluation/logs/`. Invalid configurations return `CONFIG_ERROR` with a null weight before result acquisition. Exit 0 means every case produced a grade; exit 2 indicates unsupported cases or run errors. See [live evaluation](../runtime/README.md) and the [grade checker](../tools/README.md).

Use `--backend my_package.adapter` for another document database. Follow the [built-in adapter](adapters/basic_tests.py) and [typed result model](../values.py).
