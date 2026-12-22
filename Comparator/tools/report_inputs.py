"""Read and validate CSV and JSON inputs for evaluation reports."""
import csv
from pathlib import Path
from Comparator import strict_json

def read_csv(path: Path) -> list[dict[str, str]]:
    """Load a CSV file as a list of dictionaries, using the first row as headers."""
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))

def index_cases(rows: list[dict[str, str]]) -> dict[str, dict[str, str]]:
    """Index a list of evaluation cases by their case ID, validating the structure."""
    indexed = {row["case_id"]: row for row in rows}
    if not indexed or len(indexed) != len(rows) or not all(indexed):
        raise ValueError("Empty case table or missing or duplicate case ID")
    return indexed

def report_cases(report: dict) -> dict:
    """Extract and validate the evaluation cases from a report dictionary."""
    if not isinstance(report, dict) or report.get("mode") not in ("single", "batch"):
        raise ValueError("Expected an evaluation report from main --output")
    cases = report.get("cases")
    count = report.get("caseCount")
    if type(count) is not int or not isinstance(cases, list) or not cases or len(cases) != count:
        raise ValueError("Empty or inconsistent evaluation case list")
    if report["mode"] == "single" and len(cases) != 1:
        raise ValueError("A single evaluation must contain one case")
    records = {}
    for case in cases:
        if not isinstance(case, dict) or not isinstance(case.get("caseId"), str) or not case["caseId"]:
            raise ValueError("Missing evaluation case ID")
        cid = case["caseId"]
        if cid in records:
            raise ValueError(f"Duplicate evaluation case: {cid}")
        records[cid] = case
    return records

def read_verdicts(selection: list[dict[str, str]], report: Path | None) -> dict[str, str]:
    """Use a CSV selection and an optional report to produce a mapping of case IDs to verdicts."""
    selected = index_cases(selection)
    if report is None:
        return {key: row["expected_verdict"] for key, row in selected.items()}
    data = strict_json.loads(report.read_text(encoding="utf-8"))
    cases = report_cases(data)
    if data.get("source") != "prepared" or data["mode"] != "batch" or "runtimeError" in data:
        raise ValueError("Use a complete stored-result report generated with --all and without --live.")
    if cases.keys() != selected.keys():
        raise ValueError("The report must contain exactly the selected cases.")
    actual = {}
    for key, case in cases.items():
        grade = case.get("grade")
        if case.get("status") != "graded" or not isinstance(grade, dict) or grade.get("caseId") != key:
            raise ValueError(f"Missing or mismatched grade for case: {key}")
        if not isinstance(grade.get("verdict"), str):
            raise ValueError(f"Missing or invalid verdict for case: {key}")
        actual[key] = grade["verdict"]
    return actual
