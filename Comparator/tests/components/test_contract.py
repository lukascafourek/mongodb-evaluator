"""Tests for extended output validation and issue accounting."""
import unittest
from Comparator.evaluation.contracts.configuration import read_json
from Comparator.evaluation.contracts.output import OUTPUT, check_product_diagnostics
from Comparator.tests.components.component_helper import case_folders

class OutputContractTests(unittest.TestCase):
    """Check reported contract violations against expected violations in the repository fixtures."""

    def test_candidate_outputs(self):
        """Compare reported contract violations with each candidate's expected violations."""
        for folder in case_folders("contract_cases"):
            with self.subTest(case=folder.name):
                candidate = read_json(folder / "candidate_output.json")
                result = check_product_diagnostics(candidate, rounding_decimals=3)
                expected = read_json(folder / "expected.json")
                self.assertEqual(result, (expected["schemaValid"], expected["semanticValid"],
                                          set(expected["violations"])))

    def test_invalid_grades_with_unavailable_execution(self):
        """Reject inconsistent verdicts, weights and issues when execution is unavailable."""
        for folder in case_folders("protocol_cases"):
            grade = read_json(folder / "expected.json")
            if grade.get("executionStatus") != "unavailable":
                continue
            issues = [issue for issue in grade["issues"] if issue["code"] != "EVALUATION_UNAVAILABLE"]
            invalid_changes = [{"issues": issues}, {"verdict": "CORRECT", "weight": 1},
                               {"verdict": "PARTIALLY_CORRECT", "weight": 0.5}]
            if grade["verdict"] == "CONFIG_ERROR":
                invalid_changes.append({"weight": 0})
            if grade["verdict"] == "INCORRECT":
                invalid_changes.append({"weight": None})
            for changes in invalid_changes:
                with self.subTest(case=folder.name, changes=changes):
                    self.assertFalse(OUTPUT.is_valid({**grade, **changes}))

if __name__ == "__main__":
    unittest.main()
