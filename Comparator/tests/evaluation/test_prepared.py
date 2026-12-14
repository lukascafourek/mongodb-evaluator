"""Tests for the prepared evaluation and grading of stored results."""
from collections import Counter
from contextlib import contextmanager, nullcontext, redirect_stdout
from io import StringIO
from types import SimpleNamespace
from unittest.mock import patch
import csv
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from Comparator.evaluation.contracts.configuration import read_json
from Comparator.evaluation.coordinator import evaluate
from Comparator.evaluation.run_report import run_cases
from Comparator.evaluation.model import EvaluationCase, QuerySource, UnsupportedCase
from Comparator.evaluation.adapters import basic_tests
from Comparator.evaluation.adapters.supported import SUPPORTED_CASES, load_selection
from Comparator.parsing.results import parse_result
from Comparator.tools.prototype_result_check import compare_grade, read_grade
from Comparator.evaluation.__main__ import main

BASIC = Path(__file__).resolve().parents[2] / "BasicTests"
CASES = BASIC / "cases"
TC01 = CASES / "TC01_F1_correct_exact_reference_shape"

@contextmanager
def copied_case(source=TC01):
    """Keep a temporary copy of a prepared case folder for evaluation, excluding the expected grade file."""
    with tempfile.TemporaryDirectory() as tmp:
        yield shutil.copytree(source, Path(tmp) / source.name, ignore=shutil.ignore_patterns("expected.json"))

def stored_pair(reference, student):
    """Provide a pair of stored results for evaluation, given the reference and student JSON strings."""
    pair = tuple(parse_result(source, shape="rows") for source in (reference, student))
    return SimpleNamespace(results=lambda *args: pair)

def evaluate_prepared(folder):
    """Exercise the stored-result evaluation and grading of a prepared case."""
    return evaluate(basic_tests.load_case(folder), basic_tests.StoredResults(folder), basic_tests)

class PreparedIntegrationTests(unittest.TestCase):
    """Exercise the evaluation of prepared cases and the CLI entry point for grading."""

    def test_relaxed_projection_still_checks_common_values(self):
        """A shape mismatch in a nested field is still reported even when the projection is relaxed."""
        case = basic_tests.load_case(CASES / "TC3_015_nested_mixed_projection_correct")
        provider = stored_pair('[{"id":"one","profile":{"city":"Prague","district":"Old Town"}}]',
                               '[{"id":"one","profile":{"city":"Brno"}}]')
        grade = evaluate(case, provider, basic_tests)
        self.assertEqual(grade["verdict"], "INCORRECT")
        self.assertEqual([(issue["code"], issue["field"]) for issue in grade["issues"]],
                         [("WRONG_FIELD_VALUE", "profile.city")])

    def test_required_nested_field_across_rows(self):
        """One or more missing required fields in a nested object across multiple rows is reported."""
        query = QuerySource("db.c.find({})", "query")
        config = {"projection": {"paths": {"profile": {"mode": "ignore", "requiredFields": ["city"]}}},
                  "scoring": {"aggregationMode": "productIssueWeights"}}
        case = EvaluationCase("task", "case", config, query, query)
        complete = [{"id": key, "profile": {"city": None}} for key in ("a", "b")]
        omitted = [{"id": key, "profile": {}} for key in ("a", "b")]
        provider = stored_pair(json.dumps(complete), json.dumps(omitted))
        grade = evaluate(case, provider, basic_tests)
        self.assertEqual((grade["verdict"], grade["weight"]), ("PARTIALLY_CORRECT", 0.5))
        issue, = grade["issues"]
        self.assertEqual((issue["code"], issue["field"], issue["affectedDocuments"], issue["occurrenceCount"]),
                         ("MISSING_FIELD", "profile.city", ["a", "b"], 2))
        incomplete = json.dumps([complete[0], omitted[1]])
        grade = evaluate(case, stored_pair(incomplete, incomplete), basic_tests)
        self.assertEqual((grade["verdict"], grade["weight"]), ("CONFIG_ERROR", None))
        issue, = grade["issues"]
        self.assertEqual((issue["code"], issue["field"]), ("INVALID_REFERENCE_OUTPUT", "profile.city"))

    def test_independent_case_and_results(self):
        """Grade a case and its stored results without relying on the filesystem or a query driver."""
        query = QuerySource("db.students.find({})", "submitted query")
        case = EvaluationCase("F1", "example", {}, query, query)
        ref_text = '[{"id":"a"},{"id":"b"}]'
        student_text = '[{"id":"a"}]'
        grade = evaluate(case, stored_pair(ref_text, student_text), basic_tests)
        self.assertEqual([issue["code"] for issue in grade["issues"]], ["MISSING_DOCUMENT"])
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / case.case_id
            folder.mkdir()
            for name, content in {"query_provenance.json": json.dumps({"taskId": case.task_id, "caseId": case.case_id}),
                                  "comparison.json": "{}", "ref_query.mongodb.js": query.source,
                                  "student_query.mongodb.js": query.source, "ref_result.out": ref_text,
                                  "stud_result.out": student_text,}.items():
                (folder / name).write_text(content, encoding="utf-8")
            self.assertEqual(grade, evaluate_prepared(folder))

    def test_cli_loads_an_external_document_backend(self):
        """Run the CLI with a mock backend that provides a case and its stored results."""
        source = QuerySource("SCAN learners", "scan")
        case = EvaluationCase("course", "submission", {}, source, source)

        def inspect(text, label):
            """Accept the scan command and reject any other query driver."""
            self.assertEqual(text, "SCAN learners")
            return SimpleNamespace(collection="learners", windows=(), command_presence=lambda name: False)

        provider = stored_pair('[{"id":"a"},{"id":"b"}]', '[{"id":"a"}]')
        backend = SimpleNamespace(load_case=lambda folder: case, case_directories=lambda: [Path("example")],
                                  inspect_query=inspect, SUPPORTED_COMMANDS={"scan"}, LIVE_SOURCE="example-store",
                                  session=lambda **options: nullcontext(
                                      lambda folder, record: nullcontext(provider)))
        with tempfile.TemporaryDirectory() as tmp, patch.dict(sys.modules, {"sample_store": backend}):
            report = Path(tmp) / "report.json"
            with redirect_stdout(StringIO()):
                status = main(["--backend", "sample_store", "--all", "--live", "--output", str(report)])
            self.assertEqual(status, 0)
            result = read_json(report)
            self.assertEqual(result["source"], "example-store")
            record, = result["cases"]
            self.assertEqual(record["caseId"], case.case_id)
            self.assertEqual([issue["code"] for issue in record["grade"]["issues"]], ["MISSING_DOCUMENT"])

    def test_direct_script_from_outside_repository(self):
        """Verify that the evaluation script can be run from outside the repository and produces the expected grade."""
        with tempfile.TemporaryDirectory() as tmp:
            actual = subprocess.check_output([sys.executable, str(BASIC.parent / "evaluation/__main__.py"),
                                              str(TC01), "--output", str(Path(tmp) / "run.json")], text=True, cwd=tmp)
            self.assertEqual(read_json(Path(tmp) / "run.json")["cases"][0]["grade"], json.loads(actual))
        self.assertEqual(compare_grade(read_grade(TC01 / "expected.json"), json.loads(actual)), [])

    def test_selection_rejects_duplicate_ids_and_unknown_modes(self):
        """Reject a selection file that contains duplicate case IDs or an unknown acceptance mode."""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "selection.csv"
            for row in ("TC1,shared_dataset", "TC2,unknown"):
                with self.subTest(row=row):
                    path.write_text(f"case_id,acceptance_mode\nTC1,shared_dataset\n{row}\n", encoding="utf-8")
                    with self.assertRaises(ValueError):
                        load_selection(path)

    def test_batch_cli_saves_one_file(self):
        """Check that the CLI produces a single report file with all cases and their grades."""
        with (BASIC / "prototype_selection.csv").open(encoding="utf-8") as selection:
            required = {r["case_id"] for r in csv.DictReader(selection)}
        self.assertEqual(SUPPORTED_CASES, tuple(sorted(set(SUPPORTED_CASES))))
        self.assertEqual(set(SUPPORTED_CASES), required)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "grades.json"
            command = [sys.executable, "-m", "Comparator.evaluation", "--all", "--output", str(path)]
            process = subprocess.run(command, cwd=BASIC.parent.parent, capture_output=True, text=True, check=True)
            report = read_json(path)
            self.assertEqual(list(Path(tmp).iterdir()), [path])
            self.assertEqual(json.loads(process.stdout), report)
            self.assertEqual(report["statusCounts"], {"graded": len(SUPPORTED_CASES)})
            self.assertEqual([r["caseId"] for r in report["cases"]], list(SUPPORTED_CASES))
            self.assertEqual(report["verdictCounts"], dict(Counter(record["grade"]["verdict"]
                                                                   for record in report["cases"])))
            for record in report["cases"]:
                with self.subTest(case=record["caseId"]):
                    expected = read_grade(CASES / record["caseId"] / "expected.json")
                    self.assertEqual(compare_grade(expected, record["grade"]), [])
                    for issue in record["grade"]["issues"]:
                        self.assertTrue(issue["message"].strip())

    def test_report_keeps_later_cases_after_error(self):
        """Verify that the batch CLI continues grading later cases after an earlier case fails to load."""
        with tempfile.TemporaryDirectory() as tmp:
            report = run_cases([Path(tmp) / "absent", TC01], "batch")
        self.assertEqual(report["statusCounts"], {"error": 1, "graded": 1})
        self.assertNotIn("grade", report["cases"][0])
        self.assertEqual(report["cases"][1]["grade"]["verdict"], "CORRECT")

    def test_configuration_error_grades_before_runtime(self):
        """Reuse the same configuration error verdict for every case with an invalid comparison.json file."""
        folders = [CASES / "TC3_037_contradictory_command_policy", CASES / "TC5_004_contradictory_effective_commands"]
        for live, shared in ((False, False), (True, False), (True, True)):
            with self.subTest(live=live, shared=shared), patch.object(basic_tests, "session") as session:
                report = run_cases(folders, "batch", live=live, shared=shared)
                session.assert_not_called()
            self.assertEqual(report["statusCounts"], {"graded": len(folders)})
            self.assertEqual(report["verdictCounts"], {"CONFIG_ERROR": len(folders)})
            for folder, record in zip(folders, report["cases"], strict=True):
                self.assertEqual(compare_grade(read_grade(folder / "expected.json"), record["grade"]), [])
                self.assertTrue(record["grade"]["issues"][0]["message"])

    def test_configuration_error_cli_and_distinct_failures(self):
        """Return a grade for invalid JSON or settings, but not for missing files or runtime failures."""
        with copied_case() as folder:
            path = folder / "comparison.json"
            original = path.read_text()
            path.write_text('{"projection": {}, "projection": {}}', encoding="utf-8")
            report_path = folder.parent / "report.json"
            with patch.object(basic_tests, "session") as session, redirect_stdout(StringIO()) as stdout:
                status = main([str(folder), "--live", "--output", str(report_path)])
                session.assert_not_called()
            self.assertEqual(status, 0)
            grade = json.loads(stdout.getvalue())
            self.assertEqual(grade, read_json(report_path)["cases"][0]["grade"])
            self.assertEqual((grade["verdict"], grade["weight"]), ("CONFIG_ERROR", None))
            self.assertEqual(grade["issues"][0]["code"], "INVALID_COMPARISON_CONFIG")
            path.write_text('{"projection": {"allowFlattenedNestedObjects": true}}', encoding="utf-8")
            with patch.object(basic_tests, "session") as session:
                report = run_cases([folder], "single", live=True)
                session.assert_not_called()
            self.assertEqual(report["statusCounts"], {"unsupported": 1})
            self.assertNotIn("grade", report["cases"][0])
            path.unlink()
            report = run_cases([folder], "single")
            self.assertEqual(report["statusCounts"], {"error": 1})
            self.assertNotIn("grade", report["cases"][0])
            path.write_text(original, encoding="utf-8")
            invalid = CASES / "TC3_037_contradictory_command_policy"
            with patch.object(basic_tests, "session", side_effect=RuntimeError("Docker unavailable")):
                report = run_cases([invalid, folder], "batch", live=True, shared=True)
            self.assertEqual(report["statusCounts"], {"graded": 1, "error": 1})
            self.assertEqual(report["cases"][0]["grade"]["verdict"], "CONFIG_ERROR")
            self.assertNotIn("grade", report["cases"][1])
            self.assertIn("runtimeError", report)

    def test_configuration_error_direct_evaluation(self):
        """Use the same decision when evaluating without the CLI."""
        query = QuerySource("db.c.find({})", "query")
        case = EvaluationCase("task", "case", {"numeric": {"double": {"relativeTolerance": -1}}}, query, query)
        with (patch.object(basic_tests, "inspect_pair")
              as inspect, patch.object(basic_tests.StoredResults, "results") as rows):
            grade = evaluate(case, basic_tests.StoredResults(TC01), basic_tests)
            inspect.assert_not_called()
            rows.assert_not_called()
        self.assertEqual((grade["verdict"], grade["weight"]), ("CONFIG_ERROR", None))
        self.assertEqual(grade["issues"][0]["code"], "INVALID_NUMERIC_TOLERANCE")
        self.assertEqual(grade["issues"][0]["path"], "numeric.double.relativeTolerance")

    def test_student_command_policy(self):
        """Check that the evaluation rejects a student query that violates the required and forbidden command policy."""
        source = CASES / "TC2_001A_from_TC01_F1_correct_exact_reference_shape"
        with copied_case(source) as folder:
            path = folder / "comparison.json"
            config = read_json(path)
            config["policy"].update(requiredCommands=["find"], forbiddenCommands=["$project"])
            path.write_text(json.dumps(config), encoding="utf-8")
            grade = evaluate_prepared(folder)
            self.assertEqual((grade["verdict"], grade["weight"]), ("INCORRECT", 0))
            self.assertEqual([(i["code"], i["command"]) for i in grade["issues"]],
                             [("REQUIRED_COMMAND_MISSING", "find"), ("FORBIDDEN_COMMAND_USED", "$project")])
            (folder / "student_query.mongodb.js").write_text(
                "db.students.aggregate(buildPipeline())", encoding="utf-8")
            with self.assertRaises(UnsupportedCase):
                evaluate_prepared(folder)

    def test_evaluation_without_expected_grade(self):
        """Grade without an oracle file and reject an unsupported change in row membership."""
        with copied_case() as folder:
            self.assertEqual(evaluate_prepared(folder)["verdict"], "CORRECT")
            output = folder / "stud_result.out"
            rows = read_json(output)
            rows[1] = rows[0]
            output.write_text(json.dumps(rows), encoding="utf-8")
            with self.assertRaises(UnsupportedCase):
                evaluate_prepared(folder)

    def test_unsupported_settings_stop_before_grading(self):
        """Reject a case with an unsupported projection mode before attempting to grade it."""
        with copied_case() as folder:
            path = folder / "comparison.json"
            config = read_json(path)
            config["projection"]["allowFlattenedNestedObjects"] = True
            path.write_text(json.dumps(config), encoding="utf-8")
            with self.assertRaises(UnsupportedCase):
                evaluate_prepared(folder)

if __name__ == "__main__":
    unittest.main()
