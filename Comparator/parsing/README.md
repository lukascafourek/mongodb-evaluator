# MongoDB parsers

- [Query analysis](queries.py) uses Acorn and [MQL operand roles](mql.py) to inspect commands and nested pipelines. Only outer sorts and windows describe the final result.
- [AST helpers](ast_nodes.py) retain source spans and JavaScript property order for [BSON translation](read_commands.py). Live execution supports a restricted read subset.
- [Result parsing](results.py) converts JSON/EJSON and live PyMongo rows into [typed values](../values.py).

## Regenerating MQL expressions

Run from the repository root with PyYAML installed:

```sh
git clone https://github.com/mongodb/mql-specifications.git ../mql-specifications
python Comparator/tools/generate_mql_expressions.py ../mql-specifications > /tmp/mql_expressions.py && cp /tmp/mql_expressions.py Comparator/parsing/mql_expressions.py
```

The generator reads YAML definitions from a pinned upstream revision. The existing catalogue is replaced only if generation succeeds.

[Upstream license](licenses/mql-specifications.txt)