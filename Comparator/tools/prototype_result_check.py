"""Independently compare saved comparator grades with existing BasicTests expectations."""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
import re
import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from uuid import uuid4
from networkx import Graph
from networkx.algorithms.bipartite import maximum_matching
from jsonschema import Draft202012Validator, validators
if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from Comparator import strict_json
from Comparator.evaluation.adapters.supported import SUPPORTED_CASES

COMPARATOR = Path(__file__).resolve().parents[1]
CASE_ID = re.compile(r"^[A-Za-z0-9_]+$")
# The JSON schema validator must accept decimal integers, not just Python ints.
GRADE_VALIDATOR = validators.extend(
    Draft202012Validator,
    type_checker=Draft202012Validator.TYPE_CHECKER.redefine(
        "integer", lambda checker, value: (isinstance(value, Decimal) and value.is_finite()
                                           and value == value.to_integral_value())
                                          or Draft202012Validator.TYPE_CHECKER.is_type(value, "integer")))
OUTPUT_VALIDATOR = GRADE_VALIDATOR(json.loads((COMPARATOR / "common/comparator_output_schema.json")
                                              .read_text(encoding="utf-8")))

def read_grade(path: Path) -> object:
    """Load a JSON file with decimal precision and reject non-JSON constants or duplicate keys."""
    return strict_json.loads(path.read_text(encoding="utf-8"), parse_float=Decimal)

def digest(path: Path) -> str:
    """Return the SHA-256 digest of a file as a hex string."""
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()

def read_csv(path: Path) -> list[dict[str, str]]:
    """Load a CSV file as a list of dicts, using the first row as field names."""
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))

def revision() -> str | None:
    """Return the current Git revision of the comparator, or None if unavailable."""
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"],
                                       cwd=COMPARATOR, text=True, stderr=subprocess.DEVNULL, timeout=5,).strip()
    except (OSError, subprocess.SubprocessError):
        return None

def same_value(a: object, b: object) -> bool:
    """Recursively compare two JSON values for equality, treating numbers with decimal precision."""
    if a is None or b is None:
        return a is None and b is None
    if isinstance(a, bool) or isinstance(b, bool):
        return type(a) is type(b) and a == b
    if isinstance(a, (int, float, Decimal)) and isinstance(b, (int, float, Decimal)):
        return Decimal(str(a)) == Decimal(str(b))
    if isinstance(a, dict) or isinstance(b, dict):
        return (isinstance(a, dict) and isinstance(b, dict) and a.keys() == b.keys()
                and all(same_value(a[key], b[key]) for key in a))
    if isinstance(a, list) or isinstance(b, list):
        return (isinstance(a, list) and isinstance(b, list) and len(a) == len(b)
                and all(same_value(x, y) for x, y in zip(a, b)))
    return a == b

def issue_matches(expected: dict, actual: dict) -> bool:
    """Check whether an actual issue matches the expected issue, ignoring extra fields."""
    return all(key in actual and same_value(value, actual[key]) for key, value in expected.items())

def same_issues(expected: object, actual: object) -> bool:
    """Check whether two lists of issues match, ignoring extra fields in the actual issues."""
    if not isinstance(expected, list) or not isinstance(actual, list):
        return False
    if not all(isinstance(i, dict) and isinstance(i.get("code"), str) for i in expected + actual):
        return False
    if Counter(i["code"] for i in expected) != Counter(i["code"] for i in actual):
        return False
    for code in {i["code"] for i in expected}:
        required = [i for i in expected if i["code"] == code]
        observed = [i for i in actual if i["code"] == code]
        # Use a bipartite graph to find a maximum matching between expected and actual issues with the same code.
        graph = Graph()
        expected_nodes = [("expected", i) for i in range(len(required))]
        actual_nodes = [("actual", i) for i in range(len(observed))]
        graph.add_nodes_from(expected_nodes)
        graph.add_nodes_from(actual_nodes)
        graph.add_edges_from((left, right)
                             for left, wanted in zip(expected_nodes, required)
                             for right, got in zip(actual_nodes, observed)
                             if issue_matches(wanted, got))
        matching = maximum_matching(graph, top_nodes=expected_nodes)
        if any(node not in matching for node in expected_nodes):
            return False
    return True

def compare_grade(expected: dict, actual: object) -> list[str]:
    """Compare an expected and actual grade JSON object, returning a list of differences."""
    if not isinstance(actual, dict):
        return ["Grade must be a JSON object"]
    errors = [f"Output schema {error.json_path}: {error.message}" for error in OUTPUT_VALIDATOR.iter_errors(actual)]
    for name in ("taskId", "caseId", "verdict", "weight", "issues"):
        if name not in actual:
            errors.append(f"Missing {name}")
    if errors:
        return errors
    for name in ("taskId", "caseId", "verdict", "weight"):
        if not same_value(expected.get(name), actual[name]):
            errors.append(f"{name}: expected {expected.get(name)!r}, got {actual[name]!r}")
    if "executionStatus" in expected and not same_value(expected["executionStatus"], actual.get("executionStatus")):
        errors.append("executionStatus differs from the expected status")
    if not same_issues(expected["issues"], actual["issues"]):
        errors.append("issues: occurrences or required diagnostic fields differ")
    return errors

def report_cases(report: dict) -> dict:
    """Extract a dictionary of evaluation cases from a main report, validating the structure."""
    if not isinstance(report, dict) or report.get("mode") not in ("single", "batch"):
        raise ValueError("Expected an evaluation report from main --output")
    cases = report.get("cases")
    if not isinstance(cases, list) or not cases or len(cases) != report.get("caseCount"):
        raise ValueError("Empty or inconsistent evaluation case list")
    if report["mode"] == "single" and len(cases) != 1:
        raise ValueError("A single evaluation must contain one case")
    records = {}
    for case in cases:
        if not isinstance(case, dict) or not isinstance(case.get("caseId"), str):
            raise ValueError("Missing evaluation case ID")
        cid = case["caseId"]
        if cid in records:
            raise ValueError(f"Duplicate evaluation case: {cid}")
        records[cid] = case
    return records

def run(selection: Path, index: Path, basic: Path, results: Path,
        output: Path, *, from_report: bool = False, required_cases=None) -> tuple[dict, int]:
    """Run the independent comparator grade check and return the report and exit code."""
    chosen = read_csv(selection)
    indexed = {row["case_id"]: row for row in read_csv(index)}
    selected_ids = {r["case_id"] for r in chosen}
    if not chosen or len(selected_ids) != len(chosen):
        raise ValueError("Empty selection or duplicate selected case ID")
    cases = {}
    metadata = {}
    if from_report:
        evaluation = read_grade(results)
        cases = report_cases(evaluation)
        if required_cases is not None and set(required_cases) != cases.keys():
            missing = sorted(set(required_cases) - cases.keys())
            extra = sorted(cases.keys() - set(required_cases))
            raise ValueError(f"All-supported report coverage differs: missing={missing}, extra={extra}")
        unknown = cases.keys() - selected_ids
        if unknown:
            raise ValueError(f"Cases outside prototype selection: {sorted(unknown)}")
        chosen = [row for row in chosen if row["case_id"] in cases]
        metadata = {"evaluationReport": str(results), "evaluationSha256": digest(results)}
        if "runtimeError" in evaluation:
            metadata["runtimeError"] = evaluation["runtimeError"]
    else:
        metadata["resultsDir"] = str(results)
    started = datetime.now(timezone.utc).isoformat()
    records = []
    for row in chosen:
        cid = row["case_id"]
        if not CASE_ID.fullmatch(cid) or cid not in indexed:
            raise ValueError(f"Invalid or unindexed case ID: {cid}")
        source = basic / indexed[cid]["case_path"] / "expected.json"
        actual_file = results / f"{cid}.json"
        record: dict = {"caseId": cid, "acceptanceMode": row.get("acceptance_mode", "shared_dataset"),
                        "expectedFile": str(source), "expectedSha256": digest(source),}
        if not from_report:
            record["actualFile"] = str(actual_file)
        if from_report and cases[cid].get("status") != "graded":
            record.update(status="NOT_RUN", errors=[f"Evaluation status: {cases[cid].get('status')}"])
        elif not from_report and not actual_file.is_file():
            record.update(status="NOT_RUN", errors=["No comparator grade file"])
        else:
            try:
                expected = read_grade(source)
                if from_report:
                    actual = cases[cid].get("grade")
                else:
                    record["actualSha256"] = digest(actual_file)
                    actual = read_grade(actual_file)
                differences = compare_grade(expected, actual)
                record.update(status="MATCH" if not differences else "MISMATCH", errors=differences)
            except (ValueError, UnicodeError) as exc:
                record.update(status="INVALID_JSON", errors=[str(exc)])
        records.append(record)
    counts = dict(sorted(Counter(r["status"] for r in records).items()))
    report = {"kind": "independent-comparator-grade-check",
              "startedAt": started,
              "finishedAt": datetime.now(timezone.utc).isoformat(),
              "gitRevision": revision(),
              "pythonVersion": sys.version.split()[0],
              "selectionFile": str(selection),
              "selectionSha256": digest(selection),
              "indexFile": str(index), "indexSha256": digest(index),
              **metadata,
              "caseCount": len(records),
              "counts": counts,
              "cases": records,
              "note": "Checks grading JSON only.",}
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
    exit_code = 1 if counts.get("MISMATCH") or counts.get("INVALID_JSON") \
        else (3 if counts.get("NOT_RUN") or "runtimeError" in metadata else 0)
    return report, exit_code

def main() -> int:
    """Run the independent comparator grade check on a selection of BasicTests cases."""
    parser = argparse.ArgumentParser(description=__doc__)
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--report", type=Path, help="Check cases in a saved evaluation report")
    inputs.add_argument("--results-dir", type=Path,
                        help="Check the entire selection using <case_id>.json files")
    parser.add_argument("--selection", type=Path,
                        default=COMPARATOR / "BasicTests/prototype_selection.csv")
    parser.add_argument("--index", type=Path, default=COMPARATOR / "BasicTests/test_cases_index.csv")
    parser.add_argument("--basic-dir", type=Path, default=COMPARATOR / "BasicTests")
    parser.add_argument("--output", type=Path, help="New JSON file for the check log")
    parser.add_argument("--all-supported", action="store_true",
                        help="Require a report covering every supported evaluator case")
    args = parser.parse_args()
    required_cases = None
    if args.all_supported:
        if args.report is None:
            parser.error("--all-supported requires --report")
        required_cases = SUPPORTED_CASES
    destination = args.output or (COMPARATOR / "tools" / "logs" /
                                  f"prototype_{datetime.now(timezone.utc):%Y%m%d_%H%M%S_%f}_{uuid4().hex[:8]}.json")
    try:
        report, status = run(args.selection, args.index, args.basic_dir, args.report or args.results_dir,
                             destination, from_report=args.report is not None, required_cases=required_cases)
    except (OSError, ValueError, KeyError) as exc:
        parser.error(str(exc))
    print(f"Checked {report['caseCount']} grade cases: {report['counts']}")
    print(f"Run log: {destination}")
    return status

if __name__ == "__main__":
    raise SystemExit(main())
