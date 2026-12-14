"""Tests for input validation and unavailable execution evidence."""
import unittest
from unittest.mock import Mock
from Comparator.evaluation.contracts.configuration import read_json
from Comparator.evaluation.contracts.input import protocol_decision
from Comparator.parsing.queries import analyze_query
from Comparator.tests.components.component_helper import case_folders
from Comparator.tools.prototype_result_check import compare_grade

class InputProtocolTests(unittest.TestCase):
    """Check the protocol decision for each input request against expected grades in the repository fixtures."""

    def test_invalid_configuration_precedes_execution(self):
        """An invalid configuration must not be hidden by an unavailable execution evidence."""
        folder = next(folder for folder in case_folders("protocol_cases") if folder.name.startswith("TC5_039"))
        for override, code in (
                ({"numeric": {"double": {"absoluteTolerance": -1}}}, "INVALID_NUMERIC_TOLERANCE"),
                ({"policy": {"requiredCommands": ["find"], "forbiddenCommands": ["find"]}},
                 "CONFIG_CONTRADICTORY_COMMANDS"),
                ({"projection": {"mode": "typo"}}, "INVALID_COMPARISON_CONFIG")):
            with self.subTest(override=override):
                request = read_json(folder / "input.json")
                request["configuration"] = override
                analyze = Mock(side_effect=AssertionError("query analysis must not start"))
                decision = protocol_decision(request, analyze)
                analyze.assert_not_called()
                self.assertEqual((decision["verdict"], decision["weight"]), ("CONFIG_ERROR", None))
                self.assertEqual(decision["issues"][0]["code"], code)
                self.assertNotIn("executionStatus", decision)

    def test_invalid_envelope_precedes_configuration(self):
        """An invalid envelope must not be hidden by an invalid configuration."""
        folder = next(folder for folder in case_folders("protocol_cases") if folder.name.startswith("TC5_039"))
        request = read_json(folder / "input.json")
        request.pop("referenceQuery")
        request["configuration"] = {"projection": {"mode": "typo"}}
        analyze = Mock(side_effect=AssertionError("query analysis must not start"))
        decision = protocol_decision(request, analyze)
        analyze.assert_not_called()
        self.assertEqual(decision["issues"][0]["code"], "INVALID_COMPARATOR_INPUT")
        self.assertEqual(decision["issues"][0]["path"], "referenceQuery")

    def test_execution_decisions(self):
        """Verify expected grades and the status of unavailable evaluations."""
        for folder in case_folders("protocol_cases"):
            with self.subTest(case=folder.name):
                request = read_json(folder / "input.json")
                decision = protocol_decision(request, analyze_query)
                grade = {"taskId": request["taskId"], "caseId": request["caseId"], **decision}
                self.assertEqual(compare_grade(read_json(folder / "expected.json"), grade), [])
                if any(issue["code"] == "EVALUATION_UNAVAILABLE" for issue in grade["issues"]):
                    self.assertEqual(grade["executionStatus"], "unavailable")

if __name__ == "__main__":
    unittest.main()
