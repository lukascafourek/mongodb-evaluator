# Parser experiments

Requires Bash, Docker with Buildx and internet access. Keep `BasicTests/`, `TaskTests/` and `HiddenTests/` under `Comparator/`.

Run from the repository root.

```sh
bash Comparator/experiments/parsing/run.sh
```

Each run creates a directory under `Comparator/experiments/parsing/results/`. Start with `summary.log` for an overview.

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

`queries.json` contains the query corpus and targeted examples. The runner reconstructs five parser versions from `snapshots/shared/` and local patches. Historical comparisons use the initial 50 grading cases where applicable.
