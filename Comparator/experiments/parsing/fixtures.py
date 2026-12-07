"""Prepare and compare query fixtures for the parsing experiments."""
import argparse
import csv
import json
import math
import re
import sys
from collections import Counter
from dataclasses import asdict
from pathlib import Path
from random import Random
from bson import BSON, Decimal128, Int64, ObjectId, json_util
from Comparator import parsing
from Comparator.evaluation.adapters.supported import SUPPORTED_CASES
from Comparator.parsing.queries import analyze_query
from Comparator.parsing.read_commands import read_command

def queries(supported_only=False):
    """Yield all query fixtures with their source and parsed analysis, optionally filtering to supported cases."""
    basic = Path(next(iter(parsing.__path__))).parent / "BasicTests"
    with (basic / "prototype_selection.csv").open(encoding="utf-8") as stream:
        cases = sorted(row["case_id"] for row in csv.DictReader(stream))
    if len(set(cases)) != 196 or not set(SUPPORTED_CASES) <= set(cases):
        raise ValueError("Unexpected fixture selection; check the repository revision")
    for case in cases:
        supported = case in SUPPORTED_CASES
        if supported_only and not supported:
            continue
        for role in ("ref", "student"):
            source = (basic / "cases" / case / f"{role}_query.mongodb.js").read_text(encoding="utf-8")
            yield f"{case}/{role}", supported, source, analyze_query(source)

def snapshot():
    """Serialize comparable query facts and BSON commands for a pinned revision."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--supported", action="store_true")
    options = parser.parse_args()
    report = {}
    for key, supported, source, analysis in queries(options.supported):
        item = {name: getattr(analysis, name) for name in
                ("parse_status", "structural_complete", "collection", "api", "operators_complete")}
        for name in ("commands", "operators", "sorts", "windows"):
            item[name] = [asdict(fact) for fact in getattr(analysis, name)]
        if supported:
            command = read_command(source, analysis)
            item["bson"] = BSON.encode({"collection": command.collection,
                                        "method": command.method,
                                        "arguments": command.arguments,
                                        "modifiers": command.modifiers,}).hex()
        report[key] = item
    if len(report) != (100 if options.supported else 392):
        raise ValueError("Unexpected number of queries")
    json.dump(report, sys.stdout, indent=2, sort_keys=True)

def arguments():
    """Prepare a JSON array of all literal arguments with their expected BSON encoding."""
    from Comparator.parsing.read_commands import _driver_value

    def encode(value):
        """Encode a literal value as a BSON document and return its hex representation."""
        return BSON.encode({"v": value}).hex()

    records = []
    for key, _, source, analysis in queries(supported_only=True):
        # The parser reports UTF-8 byte offsets, not Python character offsets.
        data = source.encode()
        for method, nodes in analysis.argument_nodes:
            for node in nodes:
                literal = data[node["start"]:node["end"]].decode()
                records.append(dict(case=key, method=method, literal=literal,
                                    expected=encode(_driver_value(node))))
    if len(records) != 183:
        raise ValueError(f"Expected 183 arguments, got {len(records)}")
    # Fixed literals that are not valid JSON or exceed the BSON integer range.
    for literal in ['{a:1,a:2}', '{v:NumberInt("bad")}', '{v:NumberInt("2147483648")}',
                    '{v:2147483648}', '{v:-0}', '{v:NumberLong("9223372036854775807")}',
                    '{v:NumberDecimal("1.2300")}', '{v:ISODate("2024-01-01")}',
                    '{v:ObjectId("507f1f77bcf86cd799439011")}', '{"2":1,"1":-1}', '{v:1_234}']:
        source = f"db.c.find({literal})"
        try:
            expected = encode(read_command(source, analyze_query(source)).arguments[0])
        except ValueError:
            expected = None
        records.append(dict(case="@edge", literal=literal, expected=expected))
    print(json.dumps(records))

def stages():
    """Encode selected pipeline stages and targeted MQL examples for agg-ast."""
    from Comparator.parsing.read_commands import _driver_value
    records = []
    for key, _, _, analysis in queries():
        if not analysis.structural_complete:
            continue
        nodes = analysis.argument_nodes[0][1]
        args = [_driver_value(node) for node in nodes]
        # Represent the pipeline as a list of BSON-encoded stages, with a $match stage for find() and distinct().
        if analysis.api == "aggregate":
            stages = args[0]
        else:
            if analysis.api == "distinct":
                args = args[1:]
            stages = [{"$match": args[0] if args else {}}]
            if len(args) > 1:
                stages.append({"$project": args[1]})
        records.append(dict(case=key,
                            expected=sum(op.name == "$sum" for op in analysis.operators),
                            stages=[list(BSON.encode(stage)) for stage in stages],))
    for key, stage in {"@or": {"$match": {"$or": [{"a": 1, "b": 2}]}},
                       "@embedded": {"$match": {"meta": {"name": "Ada", "active": True}}},
                       "@literal": {"$project": {"x": {"$literal": {"$sum": 1}}}},
                       "@lookup": {"$lookup": {"from": "c", "pipeline":
                           [{"$group": {"_id": None, "n": {"$sum": 1}}}], "as": "r"}},}.items():
        records.append(dict(case=key, stages=[list(BSON.encode(stage))]))
    print(json.dumps(records))

def live_rows():
    """Check direct BSON conversion against EJSON and verify exact byte limits."""
    from Comparator.parsing.results import parse_bson_rows, parse_result, ResultLimitError
    rng = Random(1729)
    for index in range(500):
        rows = []
        for _ in range(rng.randrange(1, 6)):
            n = rng.randrange(-10000, 10000)
            fields = [("a/b", [n, Int64(n), Decimal128(str(n)), n / 4]),
                      ("~name", {"text": "č", "nil": None, "flag": bool(n % 2)}),
                      ("id", ObjectId(rng.getrandbits(96).to_bytes(12, "big"))),]
            rng.shuffle(fields)
            rows.append(dict(fields))
        encoded = [json_util.dumps(row, json_options=json_util.CANONICAL_JSON_OPTIONS) for row in rows]
        expected = parse_result("[" + ",".join(encoded) + "]", shape="rows", format="ejson")
        # The live adapter budgets one separator for every row, including the first.
        limit = 2 + sum(1 + len(row.encode()) for row in encoded)
        assert parse_bson_rows(iter(rows), max_bytes=limit) == expected, index
        try:
            parse_bson_rows(iter(rows), max_bytes=limit - 1)
        except ResultLimitError:
            continue
        raise AssertionError(f"Row budget exceeded without an error at input {index}")
    tag = {"$numberInt": "4"}
    live = parse_bson_rows([{"v": tag}]).occurrences[0].field("v")
    stored = parse_result('[{"v":{"$numberInt":"4"}}]', shape="rows", format="ejson")
    assert live.field("$numberInt").data == "4"
    assert stored.occurrences[0].field("v").data == 4
    print("500 typed results and byte limits matched; BSON document and EJSON integer distinguished.")

def translator():
    """Check the pinned translator for double, negative double zero, and Int64 values with a sort specification."""
    source = 'db.c.find({n:2147483648,z:-0,l:NumberLong("2147483648")}).sort({"10":1,"2":-1})'
    cmd = read_command(source, analyze_query(source))
    values, = cmd.arguments
    assert type(values["n"]) is float and values["n"] == 2147483648
    assert type(values["l"]) is Int64 and values["l"] == 2147483648
    assert type(values["z"]) is float and values["z"] == 0 and math.copysign(1, values["z"]) == -1
    assert list(cmd.sort) == ["10", "2"]
    print("Pinned translator: double, negative double zero, Int64; sort keys", list(cmd.sort))

def corpus():
    """Collect all query fixtures and a few additional edge cases for the parsing experiments."""
    root = Path(sys.argv[1]) / "Comparator"
    queries = {str(p.relative_to(root)): p.read_text(encoding="utf-8")
               for suite in ("BasicTests", "TaskTests", "HiddenTests")
               for p in (root / suite).rglob("*.mongodb.js")}
    queries.update({"@missing_comma": "db.c.find({a:1 b:2})",
                    "@chain": "db.c.find({x:'č'}).sort({z:1}).limit(2)",
                    "@constructor": "db.c.find({x:NumberLong('9007199254740993')})",
                    "@nested_call": "db.c.find({x:other.f()}).limit(1)",
                    "@expr": "db.c.find({$expr:{$gt:[{$sum:'$grades'},0]}})",
                    "@lookup":
                        "db.c.aggregate([{$lookup:{from:'d',pipeline:[{$group:{_id:null,n:{$sum:1}}}],as:'rows'}}])",
                    "@literal": "db.c.aggregate([{$project:{a:{$literal:{$sum:1}}}}])",})
    json.dump(queries, sys.stdout)

def compare():
    """Compare Omni's collection and method chain with the comparator's analysis."""
    from Comparator.parsing.queries import analyze_queries
    sources = json.loads(Path(sys.argv[2]).read_text())
    omni = json.loads(Path(sys.argv[3]).read_text())
    paths = sorted(p for p in sources if not p.startswith("@"))
    counts = Counter()
    for offset in range(0, len(paths), 32):
        batch = paths[offset:offset + 32]
        for p, analysis in zip(batch, analyze_queries(sources[p] for p in batch), strict=True):
            candidate = omni[p]
            parsed = "error" not in candidate
            counts["omni_parse_ok" if parsed else "omni_error"] += 1
            if not analysis.structural_complete:
                continue
            same = (candidate.get("collection") == analysis.collection and
                    candidate.get("chain") == [method for method, _ in analysis.argument_nodes])
            counts["same" if same else "different"] += 1
            if Path(p).parent.name in SUPPORTED_CASES:
                counts["supported_same" if same else "supported_different"] += 1
    print(dict(sorted(counts.items())))
    for name in sorted(p for p in sources if p.startswith("@")):
        r = omni[name]
        a = r.get("analysis") or {}
        print(name, r.get("error", r.get("kind")), r.get("chain"), a.get("PipelineStages"),
              a.get("UnsupportedStage"), a.get("PredicateFields"))

def summarize():
    """Count the number of queries, stages, accepted stages, and Sum operators in the pipeline."""
    counts = dict(queries=0, stages=0, accepted=0, sums=0, different=0)
    # The regex matches either a quoted string (with possible escaped characters) or the word "Sum" as a whole word.
    tokens = re.compile(r'"(?:\\.|[^"\\])*"|\bSum\b')
    for line in sys.stdin:
        item = json.loads(line)
        if item["case"].startswith("@"):
            print(item["case"], item["stages"])
            continue
        counts["queries"] += 1
        total = 0
        failed = False
        for stage in item["stages"]:
            counts["stages"] += 1
            if "error" in stage:
                failed = True
                print(item["case"], stage["error"], file=sys.stderr)
                continue
            counts["accepted"] += 1
            total += tokens.findall(stage["tree"]).count("Sum")
        counts["sums"] += total
        if failed or total != item["expected"]:
            counts["different"] += 1
            print(item["case"], total, item["expected"], file=sys.stderr)
    print(counts)
    if counts != dict(queries=387, stages=983, accepted=983, sums=81, different=0):
        sys.exit("Counts differ from the historical report; inspect the per-case results.")

def summary():
    """Summarize the experimental results and preserve the original reports."""
    work = Path(sys.argv[1])
    mongo_log = Path(sys.argv[2])
    def heading(title):
        """Print a heading for a section of the summary."""
        print(f"\n{title}:")

    def read_json(name):
        """Read a JSON file from the working directory and return its contents as a Python object."""
        return json.loads((work / name).read_text(encoding="utf-8"))

    def show_log(name):
        """Print the contents of a log file from the working directory."""
        print((work / name).read_text(encoding="utf-8").strip())

    def compare_snapshots(before_name, after_name):
        """Compare two JSON snapshots and report the number of matching BSON commands."""
        before = read_json(before_name)
        after = read_json(after_name)
        translated = [key for key, item in before.items() if "bson" in item]
        matched = sum(before[key]["bson"] == after[key].get("bson") for key in translated)
        identical = ((work / before_name).read_bytes() == (work / after_name).read_bytes())
        print("Query files:", len(after))
        print("Identical JSON reports:", identical)
        print(f"Matching BSON commands: {matched}/{len(translated)}")
        return after

    def format_bson(value):
        """Format a BSON hex string as canonical JSON for display."""
        if value is None:
            return "Rejected"
        return json_util.dumps(BSON(bytes.fromhex(value)).decode()["v"], json_options=json_util.CANONICAL_JSON_OPTIONS)

    print("Summary of parsing experiments and BSON command comparisons:")
    heading("Tree-sitter and Acorn")
    queries = compare_snapshots("tree-sitter.json", "acorn.json")
    complete = sum(item["structural_complete"] for item in queries.values())
    errors = sum(item["parse_status"] == "parse_error" for item in queries.values())
    print("Complete structural analysis:", complete)
    print("Incomplete structural analysis:", len(queries) - complete - errors)
    print("Syntax errors:", errors)
    for key, item in queries.items():
        if not item["structural_complete"]:
            status = ("Syntax error" if item["parse_status"] == "parse_error" else "Incomplete analysis")
            print(f"\t{key}: {status}")
    heading("MQL operand roles")
    compare_snapshots("before-roles.json", "operand-roles.json")
    heading("Query corpus")
    sources = read_json("queries.json")
    corpus = [source for key, source in sources.items() if not key.startswith("@")]
    print("MongoDB shell files:", len(corpus))
    print("Distinct source texts:", len(set(corpus)))
    print("Additional targeted examples:", len(sources) - len(corpus))
    heading("Bytebase Omni")
    print("Agreement concerns collection names and ordered method chains.")
    show_log("omni.log")
    heading("esquery")
    print("Global and local selectors compared with the receiver-chain walk.")
    show_log("esquery.log")
    heading("UCAST")
    print("Identical trees for a single $or branch and its direct filter:")
    show_log("ucast.log")
    heading("MongoSQL agg-ast")
    print("Stage acceptance, $sum occurrences and targeted examples:")
    show_log("agg.log")
    heading("Shell BSON Parser")
    lines = (work / "shell.log").read_text(encoding="utf-8").splitlines()
    for line in lines:
        if not line.startswith('{"case":'):
            print(line)
            continue
        record = json.loads(line)
        if record["expected"] == record["actual"]:
            print(f'{record["literal"]}: MATCH')
        else:
            print(f'{record["literal"]}: DIFFERENT')
            print("\tOriginal translator:", format_bson(record["expected"]))
            print("\tShell BSON Parser:", format_bson(record["actual"]))
    heading("Live BSON result conversion")
    print("Random seed: 1729")
    show_log("rows.log")
    heading("Historical translator")
    show_log("translator.log")
    heading("MongoDB and mongosh")
    for line in mongo_log.read_text(encoding="utf-8").splitlines():
        if line.startswith(("about to fork", "forked process", "child process")):
            continue
        print(line)
    print("\nSee the individual JSON and log files for detailed evidence.")

if __name__ == "__main__":
    commands = {function.__name__: function for function in (
        snapshot, arguments, stages, live_rows, translator, corpus, compare, summarize, summary)}
    if len(sys.argv) < 2 or sys.argv[1] not in commands:
        sys.exit("Choose one of: " + ", ".join(commands))
    commands[sys.argv.pop(1)]()
