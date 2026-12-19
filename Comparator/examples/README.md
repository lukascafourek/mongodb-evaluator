# Thesis examples

Run from the repository root after [installing the dependencies](../evaluation/README.md).

```sh
python -m Comparator.evaluation --backend Comparator.examples.adapter --all
python -m Comparator.evaluation --backend Comparator.examples.adapter Comparator/examples/03_window
python -m unittest Comparator.tests.evaluation.test_examples
```

The first two commands grade stored results. Add `--live` to execute the queries in [Docker](../runtime/README.md) with [four books](books.mongodb.js). For a live batch, add `--shared-containers` to reuse the pair. Keep `--backend Comparator.examples.adapter` to select this dataset.

| Example | What the checker verifies | Verdict | Weight |
| --- | --- | --- | --- |
| [01_penalty](01_penalty/case_description.md) | One omitted price column affects three books but incurs one penalty. | PARTIALLY_CORRECT | 0.5 |
| [02_arrays](02_arrays/case_description.md) | Chapter order matters. Ratings may be reordered but the second 5 is missing. The minimum weight applies. | PARTIALLY_CORRECT | 0.8 |
| [03_window](03_window/case_description.md) | The full ordered prices explain the shift from offset 1 to 2. | INCORRECT | 0 |
| [04_derivation](04_derivation/case_description.md) | Both queries return 80. The parser cannot verify the required calculation through the helper. | NEEDS_REVIEW | null |

Each folder contains a case description, task settings, query pair, identifiers, stored outputs and expected grade. The unit test checks the grades against `expected.json`.
