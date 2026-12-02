"""Tests for resolving task overrides against grading presets."""
import unittest
from Comparator.evaluation.contracts.configuration import read_json, resolve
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
