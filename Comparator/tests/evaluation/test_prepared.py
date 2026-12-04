"""Tests for the prepared evaluation and grading of stored results."""
from contextlib import nullcontext, redirect_stdout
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
from hypothesis import given, strategies as st
from Comparator.evaluation.comparison.rows import compare, compare_visible_rows
from Comparator.evaluation.contracts.configuration import ConfigurationError, read_json, resolve
from Comparator.evaluation.coordinator import evaluate
from Comparator.evaluation.run_report import run_cases
from Comparator.evaluation.model import EvaluationCase, QuerySource
from Comparator.evaluation.model import UnsupportedCase
from Comparator.evaluation.adapters import basic_tests
from Comparator.evaluation.adapters.supported import SUPPORTED_CASES
from Comparator.parsing.results import parse_result
from Comparator.tools.prototype_result_check import compare_grade, read_grade
from Comparator.evaluation.__main__ import main

BASIC = Path(__file__).resolve().parents[2] / "BasicTests"
CASES = BASIC / "cases"
TC01 = CASES / "TC01_F1_correct_exact_reference_shape"

def evaluate_prepared(folder):
    """Exercise the stored-result evaluation and grading of a prepared case."""
    return evaluate(basic_tests.load_case(folder), basic_tests.StoredResults(folder), basic_tests)

class PreparedIntegrationTests(unittest.TestCase):
    """Exercise the evaluation of prepared cases and the CLI entry point for grading."""

    @given(st.lists(st.integers(-100, 100), min_size=1, max_size=12))
    def test_array_permutation_and_multiplicity(self, items):
        """Reordering an array is acceptable, but adding or removing items is not."""
        arrays = {"defaultOrder": "ignore", "paths": {}}

        def rows(values):
            """Build a typed row occurrence from a single document with the given array values."""
            return parse_result(json.dumps([{"id": "one", "values": values}]), shape="rows").occurrences

        ref = rows(items)
        reversed_items = list(reversed(items))
        codes = [issue.code for issue in compare(ref, rows(reversed_items), arrays)]
        self.assertEqual(codes, [] if items == reversed_items else ["ACCEPTABLE_ARRAY_ORDER_DIFFERENCE"])
        self.assertEqual([issue.code for issue in compare(ref, rows(items + items[:1]), arrays)], ["EXTRA_ARRAY_ITEM"])

    def test_relaxed_projection_still_checks_common_values(self):
        """A shape mismatch in a nested field is still reported even when the projection is relaxed."""
        case = basic_tests.load_case(CASES / "TC3_015_nested_mixed_projection_correct")
        reference = parse_result('[{"id":"one","profile":{"city":"Prague","district":"Old Town"}}]', shape="rows")
        student = parse_result('[{"id":"one","profile":{"city":"Brno"}}]', shape="rows")
        provider = SimpleNamespace(results=lambda *args: (reference, student))
        grade = evaluate(case, provider, basic_tests)
        self.assertEqual(grade["verdict"], "INCORRECT")
        self.assertEqual([(issue["code"], issue["field"]) for issue in grade["issues"]],
                         [("WRONG_FIELD_VALUE", "profile.city")])

    def test_nested_double_underscore_field(self):
        """MongoDB-style nested fields with double underscores are preserved and compared."""
        arrays = {"defaultOrder": "respect", "paths": {}}
        ref = parse_result('[{"id":"a","details":{"__value":"A"}}]', shape="rows")
        actual = parse_result('[{"id":"a","details":{"__value":"B"}}]', shape="rows")
        finding, = compare(ref.occurrences, actual.occurrences, arrays)
        self.assertEqual((finding.code, finding.field), ("WRONG_FIELD_VALUE", "details.__value"))

    def test_independent_case_and_results(self):
        """Grade a case and its stored results without relying on the filesystem or a query driver."""
        query = QuerySource("db.students.find({})", "submitted query")
        case = EvaluationCase("F1", "example", {}, query, query)
        ref_text = '[{"id":"a"},{"id":"b"}]'
        student_text = '[{"id":"a"}]'

        class MemoryResults:
            """Return the supplied documents as typed rows."""

            def results(self, case, reference, student):
                """Return two reference documents and one student document."""
                return parse_result(ref_text, shape="rows"), parse_result(student_text, shape="rows")

        grade = evaluate(case, MemoryResults(), basic_tests)
        self.assertEqual([issue["code"] for issue in grade["issues"]], ["MISSING_DOCUMENT"])
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / case.case_id
            folder.mkdir()
            for name, content in {"query_provenance.json": json.dumps({"taskId": case.task_id, "caseId": case.case_id}),
                                  "comparison.json": "{}",
                                  "ref_query.mongodb.js": query.source,
                                  "student_query.mongodb.js": query.source,
                                  "ref_result.out": ref_text,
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

        class Rows:
            """Return fewer student documents to exercise real scoring."""

            def results(self, case, reference, student):
                """Provide typed document rows independently of a query driver."""
                return (parse_result('[{"id":"a"},{"id":"b"}]', shape="rows"),
                        parse_result('[{"id":"a"}]', shape="rows"))

        backend = SimpleNamespace(load_case=lambda folder: case, case_directories=lambda: [Path("example")],
                                  inspect_query=inspect, SUPPORTED_COMMANDS={"scan"}, LIVE_SOURCE="example-store",
                                  session=lambda **options: nullcontext(
                                      lambda folder, record: nullcontext(Rows())))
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

    def test_stored_grades(self):
        """Check that every supported case has a stored expected grade and that the evaluation matches it."""
        with (BASIC / "prototype_selection.csv").open(encoding="utf-8") as selection:
            required = {r["case_id"] for r in csv.DictReader(selection)}
        self.assertEqual(SUPPORTED_CASES, tuple(sorted(set(SUPPORTED_CASES))))
        for case_id in SUPPORTED_CASES:
            with self.subTest(case=case_id):
                self.assertIn(case_id, required)
                folder = CASES / case_id
                grade = evaluate_prepared(folder)
                self.assertEqual(compare_grade(read_grade(folder / "expected.json"), grade), [])

    def test_direct_script_from_outside_repository(self):
        """Verify that the evaluation script can be run from outside the repository and produces the expected grade."""
        with tempfile.TemporaryDirectory() as tmp:
            actual = subprocess.check_output([sys.executable, str(BASIC.parent / "evaluation/__main__.py"),
                                              str(TC01), "--output", str(Path(tmp) / "run.json")], text=True, cwd=tmp)
            self.assertEqual(read_json(Path(tmp) / "run.json")["cases"][0]["grade"], json.loads(actual))
        self.assertEqual(compare_grade(read_grade(TC01 / "expected.json"), json.loads(actual)), [])

    def test_batch_cli_saves_one_file(self):
        """Check that the CLI produces a single report file with all cases and their grades."""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "grades.json"
            command = [sys.executable, "-m", "Comparator.evaluation", "--all", "--output", str(path)]
            process = subprocess.run(command, cwd=BASIC.parent.parent, capture_output=True, text=True, check=True)
            report = read_json(path)
            self.assertEqual(list(Path(tmp).iterdir()), [path])
            self.assertEqual(json.loads(process.stdout), report)
            self.assertEqual(report["statusCounts"], {"graded": len(SUPPORTED_CASES)})
            self.assertEqual([r["caseId"] for r in report["cases"]], list(SUPPORTED_CASES))
            for record in report["cases"]:
                for issue in record["grade"]["issues"]:
                    self.assertTrue(issue["message"].strip())

    def test_report_keeps_later_cases_after_error(self):
        """Verify that the batch CLI continues grading later cases after an earlier case fails to load."""
        from Comparator.evaluation.run_report import run_cases
        with tempfile.TemporaryDirectory() as tmp:
            report = run_cases([Path(tmp) / "absent", TC01], "batch")
        self.assertEqual(report["statusCounts"], {"error": 1, "graded": 1})
        self.assertNotIn("grade", report["cases"][0])
        self.assertEqual(report["cases"][1]["grade"]["verdict"], "CORRECT")

    def test_configuration_error_grades_before_runtime(self):
        """Reuse the same configuration error verdict for every case with an invalid comparison.json file."""
        cases = ("TC3_037_contradictory_command_policy", "TC3_045_negative_numeric_tolerance_config",
                 "TC4_028_negative_required_limit", "TC4_029_invalid_sort_direction",
                 "TC4_030_unknown_projection_mode", "TC5_056_config_error_precedes_wrong_document",
                 "TC5_004_contradictory_effective_commands", "TC5_005_unknown_projection_mode",
                 "TC5_012_negative_double_tolerance")
        folders = [CASES / name for name in cases]
        for live, shared in ((False, False), (True, False), (True, True)):
            with self.subTest(live=live, shared=shared), patch.object(basic_tests, "session") as session:
                report = run_cases(folders, "batch", live=live, shared=shared)
                session.assert_not_called()
            self.assertEqual(report["statusCounts"], {"graded": len(cases)})
            self.assertEqual(report["verdictCounts"], {"CONFIG_ERROR": len(cases)})
            for folder, record in zip(folders, report["cases"], strict=True):
                self.assertEqual(compare_grade(read_grade(folder / "expected.json"), record["grade"]), [])
                self.assertTrue(record["grade"]["issues"][0]["message"])

    def test_configuration_error_cli_and_distinct_failures(self):
        """Return a grade for invalid JSON or settings, but not for missing files or runtime failures."""
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / TC01.name
            shutil.copytree(TC01, folder)
            path = folder / "comparison.json"
            original = path.read_text()
            path.write_text('{"projection": {}, "projection": {}}', encoding="utf-8")
            report_path = Path(tmp) / "report.json"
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

    def test_configuration_error_mixed_batch(self):
        """Keep grading valid cases in a batch even when some cases have invalid configurations."""
        invalid = CASES / "TC3_037_contradictory_command_policy"
        report = run_cases([TC01, invalid], "batch")
        self.assertEqual(report["statusCounts"], {"graded": 2})
        self.assertEqual(report["verdictCounts"], {"CORRECT": 1, "CONFIG_ERROR": 1})
        for folder, record in zip([TC01, invalid], report["cases"], strict=True):
            self.assertEqual(compare_grade(read_grade(folder / "expected.json"), record["grade"]), [])

    def test_configuration_error_direct_evaluation(self):
        """Use the same decision when evaluating without the CLI."""
        query = QuerySource("db.c.find({})", "query")
        case = EvaluationCase("task", "case", {"numeric": {"double": {"relativeTolerance": -1}}}, query, query)
        with patch.object(basic_tests, "inspect_pair") as inspect, patch.object(basic_tests.StoredResults, "results") as rows:
            grade = evaluate(case, basic_tests.StoredResults(TC01), basic_tests)
            inspect.assert_not_called()
            rows.assert_not_called()
        self.assertEqual((grade["verdict"], grade["weight"]), ("CONFIG_ERROR", None))
        self.assertEqual(grade["issues"][0]["code"], "INVALID_NUMERIC_TOLERANCE")
        self.assertEqual(grade["issues"][0]["path"], "numeric.double.relativeTolerance")

    def test_student_command_policy(self):
        """Check that the evaluation rejects a student query that violates the required and forbidden command policy."""
        source = CASES / "TC2_001A_from_TC01_F1_correct_exact_reference_shape"
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / source.name
            shutil.copytree(source, folder)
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
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / TC01.name
            shutil.copytree(TC01, folder, ignore=shutil.ignore_patterns("expected.json"))
            self.assertEqual(evaluate_prepared(folder)["verdict"], "CORRECT")
            output = folder / "stud_result.out"
            rows = read_json(output)
            rows[1] = rows[0]
            output.write_text(json.dumps(rows), encoding="utf-8")
            with self.assertRaises(UnsupportedCase):
                evaluate_prepared(folder)

    def test_json_values_and_array_occurrences(self):
        """Distinguish between JSON values and array occurrences when comparing single-document results."""
        arrays = {"defaultOrder": "ignore", "paths": {}}

        def compare_values(a, b):
            """Compare two JSON values as single-document results and return the findings."""

            def rows(value):
                """Parse a single JSON value into a typed row occurrence for comparison."""
                return parse_result(json.dumps([value]), shape="rows").occurrences

            return compare(rows(a), rows(b), arrays)

        findings = compare_values({"x": [1, 2, 2]}, {"x": [2, 1, 2]})
        self.assertEqual([(f.code, f.path) for f in findings], [("ACCEPTABLE_ARRAY_ORDER_DIFFERENCE", "$.x")])
        for a, b in [({"x": None}, {}), ({"x": True}, {"x": 1}), ({"x": [1, 1, 2]}, {"x": [1, 2, 2]})]:
            with self.subTest(a=a, b=b), self.assertRaises(UnsupportedCase):
                compare_values(a, b)

    def test_ignored_projection_needs_visible_identity(self):
        """Reject a case with no common visible fields when the projection is ignored."""

        def rows(values):
            """Parse a single document with an array of values into a typed row occurrence for comparison."""
            return parse_result(json.dumps(values), shape="rows").occurrences

        for reference, student in [([{"x": 1}], [{"y": 1}]), ([{"a.b": 1}], [{"a": {"b": 1}}]),]:
            with self.subTest(reference=reference, student=student):
                finding, = compare_visible_rows(rows(reference), rows(student))
                self.assertEqual(finding.code, "NO_COMMON_VISIBLE_FIELDS")
        for reference, student in [([{"id": 1}, {"id": 2}], [{"id": 1}, {"id": 3}, {"id": 4}]),
                                   ([{"id": "a", "x": 1}, {"id": "b"}], [{"id": "a"}, {"id": "b", "x": 2}]),
                                   ([{"x": 1, "id": "a"}, {"x": 1, "id": "b"}], [{"x": 1}, {"x": 1}]),
                                   ([{"id": "a", "score": 1}], [{"id": "a", "score": 2}]),]:
            with self.subTest(reference=reference, student=student), self.assertRaises(UnsupportedCase):
                compare_visible_rows(rows(reference), rows(student))

    def test_short_result_and_ambiguous_projection(self):
        """Require evidence of subset membership and unambiguous projection matches."""

        def rows(values):
            """Parse a single document with an array of values into a typed row occurrence for comparison."""
            return parse_result(json.dumps(values), shape="rows").occurrences

        arrays = {"defaultOrder": "ignore", "paths": {}}
        reference = rows([{"x": 1}, {"x": 1}, {"x": 2}])
        finding, = compare(reference, rows([{"x": 1}, {"x": 2}]), arrays)
        self.assertEqual((finding.code, finding.expected_count, finding.actual_count), ("MISSING_DOCUMENT", 3, 2))
        with self.assertRaises(UnsupportedCase):
            compare(reference, rows([{"x": 2}, {"x": 2}]), arrays)
        with self.assertRaises(UnsupportedCase):
            compare(rows([{"id": 1, "x": 1}, {"id": 2, "x": 1}]), rows([{"x": 1}, {"x": 1}]), arrays)

    def test_unsupported_settings_stop_before_grading(self):
        """Reject a case with an unsupported projection mode before attempting to grade it."""
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / TC01.name
            shutil.copytree(TC01, folder)
            path = folder / "comparison.json"
            config = read_json(path)
            config["projection"]["allowFlattenedNestedObjects"] = True
            path.write_text(json.dumps(config), encoding="utf-8")
            with self.assertRaises(UnsupportedCase):
                evaluate_prepared(folder)

class ConfigurationTests(unittest.TestCase):
    """Exercise the resolution of task overrides, preset settings and inferred identifiers in a configuration."""

    def test_explicit_and_inherited_settings(self):
        """Distinguish between explicit settings, inherited defaults and inferred identifiers in a configuration."""
        resolved = resolve("F1", read_json(TC01 / "comparison.json"))
        self.assertEqual(resolved.origins["order", "mode"], "task")
        self.assertEqual(resolved.origins["order", "fields"], "preset")
        self.assertEqual(resolved.origins["taskId",], "case")
        self.assertEqual(resolved.origins["preset",], "legacyDefault")

    def test_nonfinite_tolerances_are_invalid(self):
        """Reject a configuration with non-finite numeric tolerances."""
        for value in (float("inf"), float("-inf"), float("nan")):
            with self.subTest(value=value), self.assertRaises(ConfigurationError) as error:
                resolve("F1", {"numeric": {"double": {"absoluteTolerance": value}}})
            self.assertEqual(error.exception.code, "INVALID_NUMERIC_TOLERANCE")
            self.assertEqual(error.exception.path, "numeric.double.absoluteTolerance")

    def test_invalid_configuration(self):
        """Reject a configuration with an invalid projection mode or an unknown override key."""
        with self.assertRaises(ConfigurationError):
            resolve("F1", {"projection": {"mode": "typo"}})
        for override in [{"taskId": "F2"},
                         {"order": {"mode": "byFields", "fields": []}},
                         {"policy": {"requiredCommands": ["find"], "forbiddenCommands": ["find"]}},
                         {"scoring": {"weights": {"UNKNOWN_ISSUE": 0.5}}}]:
            with self.subTest(override=override), self.assertRaises(ValueError):
                resolve("F1", override)

if __name__ == "__main__":
    unittest.main()
