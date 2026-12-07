#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
work=$(mktemp -d)
# Preserve the results of each run in a separate directory inside the project.
cleanup() {
    local status=$?
    trap - EXIT
    for report in "$work"/*.json "$work"/*.jsonl "$work"/*.log; do
        if [[ ! -f "$report" ]]; then continue; fi
        case "${report##*/}" in package.json|package-lock.json) continue ;; esac
        cp "$report" /results/ || status=1
    done
    exit "$status"
}
trap cleanup EXIT
cd "$here"
# Build each parser in isolation. Only the test inputs are shared.
for version in tree-sitter acorn before-roles operand-roles translator; do
    tree="$work/$version"
    mkdir -p "$tree/Comparator"
    cp -R "$here/snapshots/shared/." "$tree/Comparator/"
    for package in . parsing evaluation evaluation/adapters; do
        touch "$tree/Comparator/$package/__init__.py"
    done
    if [[ "$version" != before-roles ]]; then
        patch --directory="$tree/Comparator" -p1 --batch --forward --fuzz=0 --silent < "$here/snapshots/$version.patch"
    fi
    if [[ "$version" == before-roles ]]; then
        # The frozen read_commands module imports queries via the snapshot package path.
        snapshot="$tree/Comparator/experiments/parsing/snapshots/shared"
        mkdir -p "$snapshot"
        ln -s "$tree/Comparator/parsing" "$snapshot/parsing"
    fi
    for suite in BasicTests HiddenTests TaskTests; do
        ln -s "/fixtures/$suite" "$tree/Comparator/$suite"
    done
    python3 -m venv "$tree/env"
    py="$tree/env/bin/python"
    "$py" -m pip install -q -r "$tree/Comparator/requirements.txt"
    npm ci --ignore-scripts --prefix "$tree/Comparator" >&2
    case "$version" in
        tree-sitter|acorn) scope=() ;;
        before-roles|operand-roles) scope=(--supported) ;;
        translator) continue ;;
    esac
    PYTHONPATH="$tree" "$py" fixtures.py snapshot "${scope[@]}" > "$work/$version.json"
done
diff -u "$work/tree-sitter.json" "$work/acorn.json"
echo "Tree-sitter and Acorn: identical facts and command bytes"
diff -u "$work/before-roles.json" "$work/operand-roles.json"
echo "MQL operand roles: identical facts and command bytes"
py="$work/translator/env/bin/python"
cp package*.json "$work/"
npm ci --prefix "$work" --ignore-scripts
export NODE_PATH="$work/node_modules"
export PYTHONPATH="$work/translator"
# Syntax and operator evidence
"$py" fixtures.py corpus "$work/translator" > "$work/queries.json"
node esquery.cjs "$work/translator" < "$work/queries.json" | tee "$work/esquery.log"
node ucast.cjs | tee "$work/ucast.log"
git clone -q https://github.com/bytebase/omni "$work/omni"
git -C "$work/omni" checkout -q --detach 7f48e980d823f3f6e9674c2ff012348277c3d230
cp omni.go "$work/omni/experiment.go"
(cd "$work/omni" && go run experiment.go) < "$work/queries.json" > "$work/omni.json"
"$py" fixtures.py compare "$work/translator" "$work/queries.json" "$work/omni.json" | tee "$work/omni.log"
# BSON conversion and translator checks
"$py" fixtures.py live_rows | tee "$work/rows.log"
"$py" fixtures.py translator | tee "$work/translator.log"
# Use the earlier translator to reproduce the original candidate comparison.
export PYTHONPATH="$work/acorn"
py="$work/acorn/env/bin/python"
"$py" fixtures.py arguments > "$work/arguments.json"
node shell.cjs < "$work/arguments.json" | tee "$work/shell.log"
# Aggregation AST experiment
"$py" fixtures.py stages > "$work/stages.json"
git clone -q https://github.com/mongodb/mongosql "$work/mongosql"
git -C "$work/mongosql" checkout -q --detach 36853bb05cd7b12371f00eb6778ebda0d678615f
mkdir -p "$work/mongosql/agg-ast/ast/examples"
cp probe.rs "$work/mongosql/agg-ast/ast/examples/comparator_probe.rs"
(cd "$work/mongosql" && cargo run --quiet --locked -p agg-ast --example comparator_probe) < "$work/stages.json" > "$work/trees.jsonl"
"$py" fixtures.py summarize < "$work/trees.jsonl" | tee "$work/agg.log"
# Summarize all experimental results.
"$py" fixtures.py summary "$work" /results/mongo.log > "$work/summary.tmp"
mv "$work/summary.tmp" "$work/summary.log"
cat "$work/summary.log"
