"""Check the four appendix examples reproducible without a database."""
import unittest
from Comparator.examples import adapter
from Comparator.evaluation.run_report import run_cases
from Comparator.tools.prototype_result_check import compare_grade, read_grade

class ThesisExamplesTests(unittest.TestCase):
    """Keep the four appendix examples reproducible without a database."""

    def test_stored_grades(self):
        """Check that the four appendix examples are reproducible without a database."""
        folders = adapter.case_directories()
        self.assertEqual(len(folders), 4)
        report = run_cases(folders, "batch", backend=adapter)
        for folder, record in zip(folders, report["cases"], strict=True):
            with self.subTest(example=folder.name):
                self.assertEqual(record["status"], "graded", record.get("error"))
                expected = read_grade(folder / "expected.json")
                self.assertEqual(compare_grade(expected, record["grade"]), [])
