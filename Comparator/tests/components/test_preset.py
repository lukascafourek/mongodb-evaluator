"""Tests for resolving task overrides against grading presets."""
import unittest
from Comparator.evaluation.contracts.configuration import ConfigurationError, read_json, resolve
from Comparator.tests.components.component_helper import case_folders

class PresetResolutionTests(unittest.TestCase):
    """Check the resolution of task overrides against grading presets in the repository fixtures."""

    def test_resolved_settings(self):
        """Resolve each task override and compare the full settings with its expected configuration."""
        for folder in case_folders("preset_cases"):
            with self.subTest(case=folder.name):
                override = read_json(folder / "override.json")
                resolved = resolve(override["taskId"], override, read_json(folder / "preset.json"))
                expected = read_json(folder / "expected.json")
                self.assertTrue(expected["schemaValid"] and expected["semanticValid"])
                self.assertEqual(resolved.settings, expected["resolvedConfig"])

    def test_exact_double_default_and_explicit_bounds(self):
        """Zero is a valid bound and the task can opt into either tolerance separately."""
        exact = {"absoluteTolerance": 0, "relativeTolerance": 0}
        self.assertEqual(resolve("T", {}).settings["numeric"]["double"], exact)
        override = {"numeric": {"double": {"relativeTolerance": 1e-14}}}
        self.assertEqual(resolve("T", override).settings["numeric"]["double"],
                         {**exact, "relativeTolerance": 1e-14})

    def test_resolutions_do_not_share_mutable_settings(self):
        """An independently resolved configuration owns its nested objects and lists."""
        folder = next(iter(case_folders("preset_cases")))
        preset = read_json(folder / "preset.json")
        override = read_json(folder / "override.json")
        first = resolve(override["taskId"], override, preset)
        second = resolve(override["taskId"], override, preset)
        first.settings["policy"]["requiredCommands"].append("test-only")
        self.assertNotIn("test-only", second.settings["policy"]["requiredCommands"])
        self.assertEqual(preset, read_json(folder / "preset.json"))
        self.assertEqual(override, read_json(folder / "override.json"))

    def test_explicit_and_inherited_settings(self):
        """Distinguish between explicitly set and inherited settings in the resolved configuration."""
        resolved = resolve("F1", {"order": {"mode": "ignore"}})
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
        """Reject a configuration with an invalid field value or an unknown override key."""
        with self.assertRaises(ConfigurationError):
            resolve("F1", {"projection": {"mode": "typo"}})
        for override in [{"taskId": "F2"}, {"order": {"mode": "byFields", "fields": []}},
                         {"policy": {"requiredCommands": ["find"], "forbiddenCommands": ["find"]}},
                         {"scoring": {"weights": {"UNKNOWN_ISSUE": 0.5}}}]:
            with self.subTest(override=override), self.assertRaises(ValueError):
                resolve("F1", override)

if __name__ == "__main__":
    unittest.main()
