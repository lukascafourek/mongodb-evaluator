"""Generate the parser's expression catalogue from a local checkout of mongodb/mql-specifications."""
import argparse
from pathlib import Path
import subprocess
import yaml

# The pinned revision of the upstream repository to read definitions from.
REVISION = "c311859769689ec336a72a37e24d1b7da7e9e26f"
# These object grammars were checked for shorthand forms and opaque arguments.
NAMED_OPERATORS = {"$cond", "$dateFromString", "$dateToString", "$filter", "$firstN", "$lastN", "$let",
                   "$ltrim", "$map", "$maxN", "$minN", "$replaceAll", "$replaceOne", "$rtrim",
                   "$setField", "$sortArray", "$trim", "$unsetField",}

def argument_types(argument):
    """Return the BSON or MQL type names accepted by one specification argument."""
    return {kind if isinstance(kind, str) else kind["name"] for kind in argument["type"]}

def is_expression(kind):
    """Identify operands that MongoDB evaluates as expressions."""
    return kind == "expression" or kind.startswith("resolvesTo")

def named_arguments(definition):
    """Extract required names and traversal roles for an object-form expression."""
    if definition["encode"] != "object":
        raise ValueError(f'Expected object arguments for {definition["name"]}')
    required = []
    roles = {}
    for argument in definition["arguments"]:
        name = argument["name"]
        types = argument_types(argument)
        if types and all(map(is_expression, types)):
            roles[name] = "expression"
        elif types == {"expressionMap"}:
            roles[name] = "fields"
        elif types == {"string"}:
            roles[name] = "string"
        elif types == {"int", "sortSpec", "sortBy"}:
            roles[name] = "sort"
        else:
            raise ValueError(f'Unknown argument types for {definition["name"]}.{name}: {types}')
        if argument.get("optional") != "true":
            required.append(name)
    return tuple(required), roles

def expression_operands(definition):
    """Positional operands must all evaluate as expressions, including typed expressions."""
    if definition["encode"] not in {"single", "array"}:
        return False
    types = set().union(*(argument_types(arg) for arg in definition.get("arguments", [])))
    return bool(types) and all(map(is_expression, types))

def main():
    """Generate the catalogue from committed YAML files at the pinned revision."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    checkout = parser.parse_args().checkout
    # Read committed blobs at the pin, including when the local worktree is modified.
    git = ["git", "-C", str(checkout)]
    files = subprocess.check_output([*git, "ls-tree", "-r", "--name-only", REVISION,
                                     "definitions/expression"], text=True).splitlines()
    names = []
    named = {}
    for path in files:
        if path.endswith(".yaml"):
            content = subprocess.check_output([*git, "show", f"{REVISION}:{path}"], text=True)
            # BaseLoader preserves BSON-tagged examples as data. Only metadata is inspected.
            definition = yaml.load(content, Loader=yaml.BaseLoader)
            if definition["name"] in NAMED_OPERATORS:
                named[definition["name"]] = named_arguments(definition)
            if expression_operands(definition):
                names.append(definition["name"])
    if named.keys() != NAMED_OPERATORS:
        raise ValueError("Missing named expression definitions")
    if not names:
        raise ValueError("No expression definitions found")
    stages = {}
    for stage in ("facet", "lookup", "unionWith"):
        path = f"definitions/stage/{stage}.yaml"
        content = subprocess.check_output([*git, "show", f"{REVISION}:{path}"], text=True)
        definition = yaml.load(content, Loader=yaml.BaseLoader)
        roles = {}
        required = []
        for arg in definition["arguments"]:
            kind, = argument_types(arg)
            if arg.get("variadic") == "object" and kind == "pipeline":
                roles["*"] = "pipeline"
                continue
            if kind not in {"pipeline", "object", "string"}:
                raise ValueError(f"Unexpected stage argument type: {kind}")
            roles[arg["name"]] = kind
            if arg.get("optional") != "true":
                required.append(arg["name"])
        stages[definition["name"]] = tuple(required), roles
    print(f"# Generated from mongodb/mql-specifications {REVISION} (Apache-2.0).")
    print("# Regenerate with Comparator/tools/generate_mql_expressions.py.")
    print("POSITIONAL_EXPRESSIONS = frozenset({")
    for name in sorted(names):
        print(f'    "{name}",')
    print("})")
    print("# Required argument names and the role of each accepted argument.")
    print("NAMED_EXPRESSIONS = {")
    for name, (required, roles) in sorted(named.items()):
        print(f"    {name!r}: ({required!r}, {roles!r}),")
    print("}")
    print("# Required arguments and operand types for stages containing pipelines.")
    print("PIPELINE_STAGES = {")
    for name, shape in stages.items():
        print(f"    {name!r}: {shape!r},")
    print("}")

if __name__ == "__main__":
    main()
