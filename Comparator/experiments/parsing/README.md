# Parser experiments

Install the contents of this directory in `Comparator/experiments/parsing/`. Keep the original `BasicTests`, `TaskTests` and `HiddenTests` fixture directories under `Comparator/`. From the repository root, run:

```sh
bash Comparator/experiments/parsing/run.sh
```

Requires Bash, Docker with Buildx, and internet access for the toolchain, dependencies and pinned third-party sources. Each run writes reports to a new directory under `Comparator/experiments/parsing/results/`.

| Experiment | Inputs and measurement |
| --- | --- |
| Tree-sitter and Acorn | Compare query facts for 392 inputs and BSON commands for the 100 supported inputs. |
| MQL operand roles | Compare facts and command bytes before and after the role change for the same 100 supported inputs. |
| Syntax and operators | Compare Omni and esquery on the fixture corpus, inspect UCAST predicates and test agg-ast on aggregation stages. |
| BSON | Compare shell parsing on query arguments and edge cases, check typed rows and byte limits, and measure the historical translator. |
| MongoDB | Check stored numeric types, field order and compound sort priority with mongosh and MongoDB 7.0.28. |

The five parser versions in `snapshots/` share identical files in `shared/`. The runner builds each version in a temporary directory. The translator snapshot preserves the field order observed in the original measurement. The current comparator tests cover the corrected behavior. Differences on targeted examples are reported findings.
