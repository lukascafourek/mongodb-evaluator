"""Unit tests for prototype_result_check.py."""
from __future__ import annotations
from decimal import Decimal
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from Comparator.tools.report_inputs import index_cases, read_verdicts, report_cases
from Comparator.tools.prototype_result_check import compare_grade, read_grade, run, same_issues, same_value

def make_case(root):
    """Create a single test case with an expected grade and selection/index files."""
    case = root / "cases/TC1"
    case.mkdir(parents=True)
    grade = {"taskId": "T", "caseId": "TC1", "verdict": "CORRECT", "weight": 1, "issues": []}
    (case / "expected.json").write_text(json.dumps(grade), encoding="utf-8")
    selection, index = root / "selection.csv", root / "index.csv"
    selection.write_text("case_id\nTC1\n", encoding="utf-8")
    index.write_text("case_id,case_path\nTC1,cases/TC1\nTC2,cases/TC2\n", encoding="utf-8")
    return selection, index, grade

class GradeCheckTests(unittest.TestCase):
    """Exercise independent grade verification and its report statuses."""

    def test_direct_script_from_outside_repository(self):
        """Run the checker directly without relying on the repository or PYTHONPATH."""
        with tempfile.TemporaryDirectory() as temp:
            script = Path(__file__).with_name("prototype_result_check.py").resolve()
            process = subprocess.run([sys.executable, "-I", str(script), "--help"],
                                     cwd=temp, capture_output=True, text=True)
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertIn("--report", process.stdout)

    def test_same_grade_and_added_details(self):
        """Allow a grade to have additional fields or details that are not in the expected grade."""
        expected = {"taskId": "T", "caseId": "TC1", "verdict": "PARTIALLY_CORRECT",
                    "weight": 0.8, "issues": [{"code": "EXTRA_FIELD", "weight": 0.8}],}
        actual = {**expected, "weight": 0.800, "issues": [{"code": "EXTRA_FIELD", "weight": 0.8, "message": "extra"}]}
        self.assertEqual(compare_grade(expected, actual), [])

    def test_invalid_output_contract_cannot_match(self):
        """Reject a grade that has unexpected fields or missing required fields."""
        grade = {"taskId": "T", "caseId": "TC1", "verdict": "CORRECT", "weight": 1, "issues": []}
        for changes in ({"executionStatus": "unavailable"}, {"outputProfile": "extended"}, {"unexpectedField": 1}):
            with self.subTest(changes=changes):
                self.assertTrue(compare_grade(grade, {**grade, **changes}))

    def test_expected_execution_status_is_checked(self):
        """Require that the executionStatus field is present and matches the expected value."""
        grade = {"taskId": "T", "caseId": "TC1", "verdict": "NEEDS_REVIEW",
                 "weight": None, "executionStatus": "unavailable",
                 "issues": [{"code": "EVALUATION_UNAVAILABLE", "weight": None}]}
        self.assertEqual(compare_grade(grade, grade), [])
        self.assertTrue(compare_grade(grade, {**grade, "executionStatus": "completed"}))

    def test_nested_diagnostics_distinguish_booleans_and_numbers(self):
        """Distinguish between boolean and numeric values in nested diagnostics."""
        required = [{"code": "WRONG_FIELD_VALUE", "weight": 0.5, "expected": {"values": [True]}}]
        observed = [{**required[0], "expected": {"values": [1]}}]
        self.assertFalse(same_issues(required, observed))
        self.assertTrue(same_value({"values": [1]}, {"values": [Decimal("1.0")]}))

    def test_grade_reader_preserves_decimal_differences(self):
        """Retain the full precision of decimal values when reading grades from JSON."""
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "grade.json"
            path.write_text('{"value": 0.123456789012345678901}', encoding="utf-8")
            a = read_grade(path)
            path.write_text('{"value": 0.123456789012345678902}', encoding="utf-8")
            b = read_grade(path)
            self.assertFalse(same_value(a, b))
            grade = {"taskId": "T", "caseId": "TC1", "verdict": "PARTIALLY_CORRECT",
                     "weight": Decimal("0.8"), "issues": []}
            self.assertEqual(compare_grade(grade, grade), [])

    def test_integral_decimal_counts_follow_json_schema(self):
        """Accept integral decimal values for expectedCount and weight, but reject non-integral decimals."""
        grade = {"taskId": "T", "caseId": "TC1", "verdict": "INCORRECT", "weight": 0,
                 "issues": [{"code": "MISSING_DOCUMENT", "weight": 0, "expectedCount": Decimal("3.0")}]}
        self.assertEqual(compare_grade(grade, grade), [])
        grade["issues"][0]["expectedCount"] = Decimal("3.1")
        self.assertTrue(compare_grade(grade, grade))

    def test_grade_reader_rejects_non_json_numbers_and_duplicate_keys(self):
        """Reject NaN, Infinity, and duplicate keys when reading grades from JSON."""
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "grade.json"
            for content in ('{"value": NaN}', '{"value": Infinity}',
                            '{"value": -Infinity}', '{"weight": 0, "weight": 1}'):
                with self.subTest(content=content):
                    path.write_text(content, encoding="utf-8")
                    with self.assertRaises(ValueError):
                        read_grade(path)

    def test_issues_keep_multiplicity(self):
        """Match issues by code and field, but allow multiple instances of the same issue."""
        required = [{"code": "MISSING_FIELD", "weight": 0.5, "field": "a"},
                    {"code": "MISSING_FIELD", "weight": 0.5, "field": "b"}]
        self.assertTrue(same_issues(required, list(reversed(required))))
        self.assertFalse(same_issues(required, required[:1]))
        self.assertFalse(same_issues(required, [required[0], required[0]]))

    def test_overlapping_same_code_matches(self):
        """Find a match for issues with the same code but different fields, and reject a mismatch."""
        broad = {"code": "MISSING_FIELD"}
        narrow = {**broad, "field": "a"}
        self.assertTrue(same_issues([broad, narrow], [narrow, {**broad, "field": "b"}]))
        self.assertFalse(same_issues([narrow, narrow], [narrow, {**broad, "field": "b"}]))

    def test_missing_fields_and_wrong_verdict(self):
        """Flag a mismatch when the actual grade is missing required fields or has a different verdict."""
        expected = {"taskId": "T", "caseId": "TC1", "verdict": "CORRECT", "weight": 1, "issues": []}
        self.assertTrue(compare_grade(expected, {"verdict": "INCORRECT"}))
        self.assertTrue(compare_grade(expected, {**expected, "verdict": "INCORRECT"}))

    def test_missing_invalid_and_matching_results(self):
        """Record a NOT_RUN status when a case is missing, and do not report a false success."""
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            selection, index, grade = make_case(root)
            results = root / "results"
            results.mkdir()
            for status, expected_code, contents in [("NOT_RUN", 3, None), ("INVALID_JSON", 1, "{bad"),
                                                    ("MATCH", 0, json.dumps(grade))]:
                with self.subTest(status=status):
                    if contents is not None:
                        (results / "TC1.json").write_text(contents, encoding="utf-8")
                    report, code = run(selection, index, root, results, root / status)
                    self.assertEqual((code, report["counts"]), (expected_code, {status: 1}))
                    self.assertTrue((root / status).is_file())

    def test_report_inputs_preserve_case_identity(self):
        """Neither index_cases nor report_cases should modify the case_id or caseId fields."""
        row = {"case_id": "TC1"}
        with self.assertRaises(ValueError):
            index_cases([row, row])
        record = {"caseId": "TC1"}
        for count, cases in [(True, [record]), (2, [record]), (2, [record, record]), (1, [{"caseId": ""}])]:
            with self.subTest(count=count, cases=cases), self.assertRaises(ValueError):
                report_cases({"mode": "batch", "caseCount": count, "cases": cases})

    def test_graph_verdicts_require_complete_stored_grades(self):
        """Plot verdicts from a stored evaluation report, and reject incomplete or inconsistent reports."""
        selection = [{"case_id": "TC1", "expected_verdict": "CORRECT"}]
        self.assertEqual(read_verdicts(selection, None), {"TC1": "CORRECT"})
        grade = {"caseId": "TC1", "verdict": "INCORRECT"}
        record = {"caseId": "TC1", "status": "graded", "grade": grade}
        report = {"source": "prepared", "mode": "batch", "caseCount": 1, "cases": [record]}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "grades.json"
            path.write_text(json.dumps(report), encoding="utf-8")
            self.assertEqual(read_verdicts(selection, path), {"TC1": "INCORRECT"})
            for change in ({"source": "mongodb"}, {"runtimeError": {}}, {"caseCount": 2},
                           {"cases": [{**record, "status": "error"}]},
                           {"cases": [{**record, "grade": {**grade, "caseId": "TC2"}}]}):
                with self.subTest(change=change), self.assertRaises(ValueError):
                    path.write_text(json.dumps({**report, **change}), encoding="utf-8")
                    read_verdicts(selection, path)

    def test_check_saved_evaluation(self):
        """Single and batch modes should check saved evaluation results and report the correct status."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            selection, index, grade = make_case(root)
            selection.write_text("case_id\nTC1\nTC2\n")
            for mode, status, actual, outcome, code in [("single", "graded", grade, "MATCH", 0),
                                                        ("batch", "graded", {**grade, "weight": 0}, "MISMATCH", 1),
                                                        ("batch", "unsupported", None, "NOT_RUN", 3),]:
                with self.subTest(outcome=outcome):
                    record = {"caseId": "TC1", "grade": actual, "status": status}
                    source = root / "main.json"
                    source.write_text(json.dumps({"mode": mode, "caseCount": 1, "cases": [record]}))
                    with self.assertRaisesRegex(ValueError, "missing=.*TC2"):
                        run(selection, index, root, source, root / "incomplete.json",
                            from_report=True, all_supported=True)
                    report, exit_code = run(selection, index, root, source, root / f"{outcome}.json", from_report=True)
                    self.assertEqual((report["counts"], exit_code), ({outcome: 1}, code))

    def test_live_coverage_excludes_only_stored_contracts(self):
        """Require that all cases in the selection are present in the stored evaluation, and report missing cases."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            selection, index, grade = make_case(root)
            selection.write_text("case_id,acceptance_mode\nTC1,shared_dataset\nTC2,invalid_output_contract\n")
            record = {"caseId": "TC1", "grade": grade, "status": "graded"}
            source = root / "main.json"
            for mode in ("mongodb", "prepared"):
                source.write_text(json.dumps({"mode": "batch", "source": mode, "caseCount": 1, "cases": [record]}))
                args = (selection, index, root, source, root / mode)
                if mode == "mongodb":
                    report, code = run(*args, from_report=True, all_supported=True)
                    self.assertEqual((code, report["counts"]), (0, {"MATCH": 1}))
                else:
                    with self.assertRaisesRegex(ValueError, "missing=.*TC2"):
                        run(*args, from_report=True, all_supported=True)

if __name__ == "__main__":
    unittest.main()
