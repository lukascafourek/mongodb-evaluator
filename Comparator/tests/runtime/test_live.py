"""Test database pair lifecycles and live batch evaluation."""
from contextlib import contextmanager
import os
from pathlib import Path
from shutil import copyfile
import tempfile
import unittest
from unittest.mock import patch
from Comparator.evaluation.contracts.configuration import read_json
from Comparator.evaluation.run_report import run_cases
from Comparator.evaluation.adapters.supported import LIVE_CASES, STORED_ONLY, SUPPORTED_CASES
from Comparator.parsing.results import parse_result
from Comparator.tools.prototype_result_check import compare_grade
from Comparator.evaluation.adapters import basic_tests
from Comparator.evaluation.coordinator import evaluate
from Comparator.evaluation.model import UnsupportedCase
from Comparator.parsing.results import ResultParseError
from Comparator.runtime.mongodb import IMAGE, SeededInstance
from Comparator.runtime.live import MongoResults, live_pair
from Comparator.tests.runtime.fixtures import CASES, TC01, fake_instance

def run_live(evidence):
    """Exercise the live runtime with a single test case and return the evaluation report."""
    with live_pair() as pair:
        return evaluate(basic_tests.load_case(TC01), MongoResults(pair, evidence), basic_tests)

class RuntimeTests(unittest.TestCase):
    """Check the live runtime behavior for a single test case and the Docker acceptance run."""

    def test_acceptance_modes_cover_the_selection(self):
        """Verify that the supported cases and live cases are consistent with the stored-only cases."""
        self.assertEqual(len(SUPPORTED_CASES), 196)
        self.assertEqual(len(LIVE_CASES), 193)
        self.assertEqual(set(SUPPORTED_CASES) - set(LIVE_CASES), STORED_ONLY)
        self.assertEqual(tuple(folder.name for folder in basic_tests.live_case_directories()), LIVE_CASES)

    def test_malformed_result_is_independent_of_student_syntax(self):
        """Distinguish between a malformed result and a student syntax error in the live runtime."""
        source = CASES / sorted(STORED_ONLY)[0]
        case = basic_tests.load_case(source)
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            provider = basic_tests.StoredResults(folder)
            copyfile(source / "ref_result.out", folder / "ref_result.out")
            (folder / "stud_result.out").write_text("[", encoding="utf-8")
            grade = evaluate(case, provider, basic_tests)
            self.assertEqual([issue["code"] for issue in grade["issues"]], ["INVALID_OUTPUT"])
            (folder / "stud_result.out").write_text("[]", encoding="utf-8")
            with self.assertRaises(UnsupportedCase):
                evaluate(case, provider, basic_tests)
            (folder / "ref_result.out").write_text("[", encoding="utf-8")
            with self.assertRaises(ResultParseError):
                evaluate(case, provider, basic_tests)

    def test_state_checks_and_cleanup(self):
        """Verify that the runtime detects state changes and cleans up the database instances."""
        active = []

        @contextmanager
        def instance(image, seed):
            """Yield a stand-in database handle for the runtime lifecycle check."""
            handle = object()
            active.append(handle)
            try:
                yield SeededInstance(str(id(handle)), handle, "same-image")
            finally:
                active.remove(handle)

        state = {"students": {"documents": 40, "dataSha256": "a"}, "subjects": {"documents": 20}}
        changed = {**state, "students": {"documents": 40, "dataSha256": "b"}}
        rows = parse_result('[{"studentNumber":"test"}]', shape="rows")
        with (patch("Comparator.runtime.live.seeded_instance", side_effect=instance),
              patch("Comparator.runtime.live.database_state", side_effect=[state, changed, state, state]),
              patch("Comparator.runtime.live.query_rows", return_value=rows) as execute):
            evidence = {}
            with self.assertRaisesRegex(RuntimeError, "states differ"):
                run_live(evidence)
            self.assertFalse(evidence["sameInitialState"])
            self.assertIn("values_changed", evidence["initialStateDifferences"])
            execute.assert_not_called()
            self.assertFalse(active)
            self.assertEqual(run_live({})["verdict"], "CORRECT")
            self.assertEqual(execute.call_count, 2)
            self.assertFalse(active)

    def test_shared_batch_detects_equal_drift(self):
        """Reject a batch run when the reference and student instances drift in the same way from the initial state."""
        state = {"students": {"documents": 40, "dataSha256": "initial"}, "subjects": {"documents": 20}}
        drift = {**state, "students": {"documents": 40, "dataSha256": "changed"}}
        with (patch("Comparator.runtime.live.seeded_instance", side_effect=fake_instance) as start,
              patch("Comparator.runtime.live.database_state", side_effect=[state, state, drift, drift]),
              patch("Comparator.runtime.live.query_rows") as execute):
            report = run_cases([TC01], "batch", live=True, shared=True)
        record, = report["cases"]
        self.assertEqual([call.args[0] for call in start.call_args_list], [IMAGE, "resolved-image"])
        self.assertEqual(record["status"], "error")
        self.assertTrue(record["runtime"]["sameInitialState"])
        self.assertFalse(record["runtime"]["matchesBaseline"])
        self.assertIn("values_changed", record["runtime"]["baselineDifferences"])
        execute.assert_not_called()

    def test_image_mismatch_releases_both_instances(self):
        """Reject mismatched images before evaluation and close both contexts."""
        released = []

        @contextmanager
        def instance(image, seed):
            """Stand in for a daemon returning a different image for the second start."""
            try:
                yield SeededInstance("container", object(), "first" if image == IMAGE else "other")
            finally:
                released.append(image)

        with patch("Comparator.runtime.live.seeded_instance", side_effect=instance):
            with self.assertRaisesRegex(RuntimeError, "different images"), live_pair():
                self.fail("Mismatched containers were accepted")
        self.assertEqual(released, ["first", IMAGE])

    def test_supported_cases_docker(self):
        """Check that the supported cases run in Docker and produce the expected runtime report."""
        shared = os.environ.get("COMPARATOR_SHARED_TEST") == "1"
        if not shared and os.environ.get("COMPARATOR_LIVE_TEST") != "1":
            self.skipTest("requires Docker")
        with tempfile.TemporaryDirectory() as tmp:
            folders = []
            for case_id in LIVE_CASES:
                folder = Path(tmp) / case_id
                folder.mkdir()
                for name in ("query_provenance.json", "comparison.json",
                             "ref_query.mongodb.js", "student_query.mongodb.js"):
                    copyfile(CASES / case_id / name, folder / name)
                folders.append(folder)
            report = run_cases(folders, "batch", live=True, shared=shared)
        self.assertNotIn("runtimeError", report)
        self.assertEqual(report["source"], "mongodb")
        self.assertEqual([r["caseId"] for r in report["cases"]], list(LIVE_CASES))
        used_containers = set()
        executed_cases = 0
        for record in report["cases"]:
            source = CASES / record["caseId"]
            with self.subTest(case_id=source.name):
                self.assertEqual(record["status"], "graded", record.get("error"))
                expected = read_json(source / "expected.json")
                self.assertEqual(compare_grade(expected, record["grade"]), [])
                if expected["verdict"] == "CONFIG_ERROR":
                    self.assertNotIn("runtime", record)
                    continue
                executed_cases += 1
                evidence = record["runtime"]
                self.assertRegex(evidence["imageId"], r"^sha256:[0-9a-f]{64}$")
                self.assertTrue(evidence["sameInitialState"])
                instances = evidence["instances"]
                self.assertNotEqual(instances["reference"]["container"], instances["student"]["container"])
                self.assertEqual(instances["reference"]["initialState"], instances["student"]["initialState"])
                for side, fixture in (("reference", "ref_result.out"), ("student", "stud_result.out")):
                    instance = instances[side]
                    if shared:
                        initial = report["initialization"]["instances"][side]
                        self.assertEqual(instance["container"], initial["container"])
                        self.assertEqual(instance["initialState"], initial["initialState"])
                        self.assertTrue(evidence["matchesBaseline"])
                    used_containers.add(instance["container"])
                    result = read_json(source / fixture)
                    if isinstance(result, list):
                        self.assertEqual(instance["returnedRows"], len(result))
                    elif isinstance(result, dict) or result is None:
                        self.assertEqual(instance["returnedRows"], int(result is not None))
                    else:
                        self.assertEqual(instance["returnedCount"], result)
        self.assertEqual(len(used_containers), 2 if shared else 2 * executed_cases)

if __name__ == "__main__":
    unittest.main()
