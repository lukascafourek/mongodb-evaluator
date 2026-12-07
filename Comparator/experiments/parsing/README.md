# Parser experiments

Keep the original `BasicTests`, `TaskTests` and `HiddenTests` fixture directories under `Comparator/`. From the repository root, run:

```sh
bash Comparator/experiments/parsing/run.sh
```

Requires Bash, Docker with Buildx, and internet access for the toolchain, dependencies and pinned third-party sources. Each run writes reports to a new directory under `Comparator/experiments/parsing/results/`. Read `summary.log` for the combined experimental results. The individual files provide detailed evidence.

| Experiment | Measurement | Reports |
| --- | --- | --- |
| Tree-sitter and Acorn | Query facts and BSON commands | `tree-sitter.json`, `acorn.json` |
| MQL operand roles | Facts and command bytes before and after the change | `before-roles.json`, `operand-roles.json` |
| Bytebase Omni | Collection names, method chains and syntax | `omni.log`, `omni.json` |
| esquery | Global and local AST selectors | `esquery.log` |
| UCAST | Preservation of explicit operators | `ucast.log` |
| MongoSQL agg-ast | Stage acceptance and operator recognition | `agg.log`, `stages.json`, `trees.jsonl` |
| Shell BSON Parser | BSON bytes and edge cases | `shell.log`, `arguments.json` |
| Live BSON conversion | Typed results and byte limits | `rows.log` |
| Historical translator | Numeric types and sort keys | `translator.log` |
| MongoDB | Stored types, field order and compound sorting | `mongo.log` |

`queries.json` contains the shell corpus and targeted examples. `snapshots/shared/` contains the frozen before-roles parser. The runner rebuilds the other four versions locally from patches, without project history or current parser sources. The historical comparisons use the initial 50 grading cases where applicable. Differences on targeted examples are reported as findings.
