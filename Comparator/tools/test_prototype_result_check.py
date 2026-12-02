"""Unit tests for prototype_result_check.py."""
from __future__ import annotations
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from decimal import Decimal

SCRIPT = Path(__file__).with_name("prototype_result_check.py")
SPEC = importlib.util.spec_from_file_location("prototype_result_check", SCRIPT)
assert SPEC and SPEC.loader
verifier = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(verifier)

class GradeCheckTests(unittest.TestCase):
    """Exercise independent grade verification and its report statuses."""

    def test_direct_script_from_outside_repository(self):
        """Run the checker directly without relying on the repository or PYTHONPATH."""
        with tempfile.TemporaryDirectory() as temp:
            process = subprocess.run([sys.executable, "-I", str(SCRIPT.resolve()), "--help"],
                                     cwd=temp, capture_output=True, text=True)
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertIn("--report", process.stdout)

    def test_same_grade_and_added_details(self):
        """Allow a grade to have additional fields or details that are not in the expected grade."""
        expected = {"taskId": "T", "caseId": "TC1", "verdict": "PARTIALLY_CORRECT",
                    "weight": 0.8, "issues": [{"code": "EXTRA_FIELD", "weight": 0.8}],}
        actual = {**expected, "weight": 0.800, "issues": [{"code": "EXTRA_FIELD", "weight": 0.8, "message": "extra"}]}
        self.assertEqual(verifier.compare_grade(expected, actual), [])

    def test_invalid_output_contract_cannot_match(self):
        """Reject a grade that has unexpected fields or missing required fields."""
        grade = {"taskId": "T", "caseId": "TC1", "verdict": "CORRECT", "weight": 1, "issues": []}
        for changes in ({"executionStatus": "unavailable"}, {"outputProfile": "extended"}, {"unexpectedField": 1}):
            with self.subTest(changes=changes):
                self.assertTrue(verifier.compare_grade(grade, {**grade, **changes}))

    def test_expected_execution_status_is_checked(self):
        """Require that the executionStatus field is present and matches the expected value."""
        grade = {"taskId": "T", "caseId": "TC1", "verdict": "NEEDS_REVIEW",
                 "weight": None, "executionStatus": "unavailable",
                 "issues": [{"code": "EVALUATION_UNAVAILABLE", "weight": None}]}
        self.assertEqual(verifier.compare_grade(grade, grade), [])
        self.assertTrue(verifier.compare_grade(grade, {**grade, "executionStatus": "completed"}))

    def test_nested_diagnostics_distinguish_booleans_and_numbers(self):
        """Distinguish between boolean and numeric values in nested diagnostics."""
        required = [{"code": "WRONG_FIELD_VALUE", "weight": 0.5, "expected": {"values": [True]}}]
        observed = [{**required[0], "expected": {"values": [1]}}]
        self.assertFalse(verifier.same_issues(required, observed))
        self.assertTrue(verifier.same_value({"values": [1]}, {"values": [Decimal("1.0")]}))

    def test_grade_reader_preserves_decimal_differences(self):
        """Retain the full precision of decimal values when reading grades from JSON."""
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "grade.json"
            path.write_text('{"value": 0.123456789012345678901}', encoding="utf-8")
            a = verifier.read_grade(path)
            path.write_text('{"value": 0.123456789012345678902}', encoding="utf-8")
            b = verifier.read_grade(path)
            self.assertFalse(verifier.same_value(a, b))
            grade = {"taskId": "T", "caseId": "TC1", "verdict": "PARTIALLY_CORRECT",
                     "weight": Decimal("0.8"), "issues": []}
            self.assertEqual(verifier.compare_grade(grade, grade), [])

    def test_integral_decimal_counts_follow_json_schema(self):
        """Accept integral decimal values for expectedCount and weight, but reject non-integral decimals."""
        grade = {"taskId": "T", "caseId": "TC1", "verdict": "INCORRECT", "weight": 0,
                 "issues": [{"code": "MISSING_DOCUMENT", "weight": 0, "expectedCount": Decimal("3.0")}]}
        self.assertEqual(verifier.compare_grade(grade, grade), [])
        grade["issues"][0]["expectedCount"] = Decimal("3.1")
        self.assertTrue(verifier.compare_grade(grade, grade))

    def test_grade_reader_rejects_non_json_numbers_and_duplicate_keys(self):
        """Reject NaN, Infinity, and duplicate keys when reading grades from JSON."""
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "grade.json"
            for content in ('{"value": NaN}', '{"value": Infinity}',
                            '{"value": -Infinity}', '{"weight": 0, "weight": 1}'):
                with self.subTest(content=content):
                    path.write_text(content, encoding="utf-8")
                    with self.assertRaises(ValueError):
                        verifier.read_grade(path)

    def test_issues_keep_multiplicity(self):
        """Match issues by code and field, but allow multiple instances of the same issue."""
        required = [{"code": "MISSING_FIELD", "weight": 0.5, "field": "a"},
                    {"code": "MISSING_FIELD", "weight": 0.5, "field": "b"}]
        self.assertTrue(verifier.same_issues(required, list(reversed(required))))
        self.assertFalse(verifier.same_issues(required, required[:1]))
        self.assertFalse(verifier.same_issues(required, [required[0], required[0]]))

    def test_overlapping_same_code_matches(self):
        """Find a match for issues with the same code but different fields, and reject a mismatch."""
        broad = {"code": "MISSING_FIELD"}
        narrow = {**broad, "field": "a"}
        self.assertTrue(verifier.same_issues([broad, narrow], [narrow, {**broad, "field": "b"}]))
        self.assertFalse(verifier.same_issues([narrow, narrow], [narrow, {**broad, "field": "b"}]))

    def test_missing_fields_and_wrong_verdict(self):
        """Flag a mismatch when the actual grade is missing required fields or has a different verdict."""
        expected = {"taskId": "T", "caseId": "TC1", "verdict": "CORRECT", "weight": 1, "issues": []}
        self.assertTrue(verifier.compare_grade(expected, {"verdict": "INCORRECT"}))
        self.assertTrue(verifier.compare_grade(expected, {**expected, "verdict": "INCORRECT"}))

    def test_not_run_and_no_false_success(self):
        """Record a NOT_RUN status when a case is missing, and do not report a false success."""
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            basic = base / "BasicTests"
            case = basic / "cases" / "TC1"
            case.mkdir(parents=True)
            grade = {"taskId": "T", "caseId": "TC1", "verdict": "CORRECT", "weight": 1, "issues": []}
            (case / "expected.json").write_text(json.dumps(grade), encoding="utf-8")
            index = basic / "test_cases_index.csv"
            index.write_text("case_id,case_path\nTC1,cases/TC1\n", encoding="utf-8")
            selection = basic / "prototype_selection.csv"
            selection.write_text("case_id\nTC1\n", encoding="utf-8")
            results = base / "results"
            results.mkdir()
            report, code = verifier.run(selection, index, basic, results, base / "logs-1")
            self.assertEqual(code, 3)
            self.assertEqual(report["counts"], {"NOT_RUN": 1})
            self.assertTrue((base / "logs-1").is_file())
            (results / "TC1.json").write_text(json.dumps(grade), encoding="utf-8")
            report, code = verifier.run(selection, index, basic, results, base / "logs-2")
            self.assertEqual(code, 0)
            self.assertEqual(report["counts"], {"MATCH": 1})
            self.assertTrue((base / "logs-1").is_file())

    def test_check_saved_evaluation(self):
        """Single and batch modes should check saved evaluation results and report the correct status."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            case = root / "cases/TC1"
            case.mkdir(parents=True)
            grade = {"taskId": "T", "caseId": "TC1", "verdict": "CORRECT", "weight": 1, "issues": []}
            (case / "expected.json").write_text(json.dumps(grade))
            selection, index = root / "selection.csv", root / "index.csv"
            selection.write_text("case_id\nTC1\nTC2\n")
            index.write_text("case_id,case_path\nTC1,cases/TC1\nTC2,cases/TC2\n")
            for mode, status, actual, outcome, code in [("single", "graded", grade, "MATCH", 0),
                                                        ("batch", "graded", {**grade, "weight": 0}, "MISMATCH", 1),
                                                        ("batch", "unsupported", None, "NOT_RUN", 3),]:
                with self.subTest(outcome=outcome):
                    record = {"caseId": "TC1", "grade": actual, "status": status}
                    source = root / "main.json"
                    source.write_text(json.dumps({"mode": mode, "caseCount": 1, "cases": [record]}))
                    with self.assertRaisesRegex(ValueError, "missing=.*TC2"):
                        verifier.run(selection, index, root, source, root / "incomplete.json",
                                     from_report=True, required_cases={"TC1", "TC2"})
                    report, exit_code = verifier.run(selection, index, root, source,
                                                     root / f"{outcome}.json", from_report=True)
                    self.assertEqual((report["counts"], exit_code), ({outcome: 1}, code))

    def test_invalid_json(self):
        """Record an INVALID_JSON status when a result file is not valid JSON."""
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            basic = base / "BasicTests"
            case = basic / "cases" / "TC1"
            case.mkdir(parents=True)
            expected = {"taskId": "T", "caseId": "TC1", "verdict": "CORRECT", "weight": 1, "issues": []}
            (case / "expected.json").write_text(json.dumps(expected), encoding="utf-8")
            (basic / "test_cases_index.csv").write_text("case_id,case_path\nTC1,cases/TC1\n", encoding="utf-8")
            (basic / "prototype_selection.csv").write_text("case_id\nTC1\n", encoding="utf-8")
            results = base / "results"
            results.mkdir()
            (results / "TC1.json").write_text("{bad", encoding="utf-8")
            report, code = verifier.run(basic / "prototype_selection.csv",
                                        basic / "test_cases_index.csv",
                                        basic, results, base / "log")
            self.assertEqual(code, 1)
            self.assertEqual(report["counts"], {"INVALID_JSON": 1})

if __name__ == "__main__":
    unittest.main()
