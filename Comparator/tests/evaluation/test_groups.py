"""Unit tests for group comparison and grading logic in the Comparator evaluation module."""
import unittest
from Comparator.evaluation.comparison.groups import check_count_order, compare_group_values
from Comparator.evaluation.contracts.configuration import resolve
from Comparator.evaluation.grading import fixture_grade
from Comparator.evaluation.model import Finding, UnsupportedCase
from Comparator.tests.evaluation.fixtures import rows

class GroupComparisonTests(unittest.TestCase):
    """Check the behavior of group comparison and grading logic with various scenarios."""

    def test_primary_and_secondary_coefficients(self):
        """Check both severity and weight for missing or incorrect primary and secondary metrics."""
        for code in ("MISSING_COMPUTED_FIELD", "WRONG_COMPUTED_VALUE"):
            for primary, verdict, weight in [(True, "INCORRECT", 0), (False, "PARTIALLY_CORRECT", 0.3)]:
                with self.subTest(code=code, primary=primary):
                    rule = {"referenceField": "total", "isPrimaryGoal": primary, "dataType": "int"}
                    config = resolve("T", {"computedFields": [rule]}).settings
                    grade = fixture_grade("T", "TC1", [Finding(code, "total", "$.total")], config)
                    self.assertEqual((grade["verdict"], grade["weight"]), (verdict, weight))

    def test_order_by_count_allows_ties_but_requires_direction(self):
        """Sorting by count should accept equal values but enforce the specified order direction."""
        order = {"fields": [{"field": "count", "direction": -1}]}
        documents = rows([{"label": "B", "count": 2}, {"label": "A", "count": 2}, {"label": "C", "count": 1}])
        check_count_order(documents, order)
        with self.assertRaises(UnsupportedCase):
            check_count_order(documents[::-1], order)

    def test_group_aliases_use_every_group_and_reject_ambiguous_values(self):
        """Use aliases to match fields across groups, but require unique evidence before accepting names."""
        computed = {"count": {"role": "count"}, "mean": {"role": "avg"}}
        reference = rows([{"label": "A", "count": 2, "mean": 2}, {"label": "B", "count": 1, "mean": 3}])
        student = rows([{"label": "B", "n": 1, "m": 3}, {"label": "A", "n": 2, "m": 2}])
        findings = compare_group_values(reference, student, computed, {}, allow_aliases=True, reference_order=True)
        self.assertEqual([issue.code for issue in findings], ["ORDER_MISMATCH", "FIELD_NAME_MISMATCH_ACCEPTED"])
        self.assertEqual(findings[1].fields, ("count", "mean"))
        with self.assertRaises(UnsupportedCase):
            compare_group_values(reference[:1], student[1:], computed, {}, allow_aliases=True)

    def test_missing_metric_does_not_hide_truncated_arrays(self):
        """Report both a missing computed field and a truncated array when the student omits values."""
        computed = {"mean": {"role": "avg"}, "items": {"role": "array"}}
        reference = rows([{"label": label, "mean": 2, "items": [1, 3]} for label in "AB"])
        student = rows([{"label": label, "items": [1]} for label in "AB"])
        arrays = {"paths": {}, "defaultOrder": "ignore", "defaultCompleteness": "allowSubsetAsPartial"}
        findings = compare_group_values(reference, student, computed, arrays)
        self.assertEqual([(issue.code, issue.path) for issue in findings],
                         [("MISSING_COMPUTED_FIELD", "$[*].mean"), ("NESTED_ARRAY_TRUNCATED", "$[*].items")])

    def test_extra_column_does_not_change_group_identity(self):
        """Match groups by their shared labels, even if the student adds extra fields."""
        reference = rows([{"label": "A", "mean": 1.5}, {"label": "B", "mean": 2}])
        student = rows([{"_id": 2, "label": "B", "mean": 2}, {"_id": 1, "label": "A", "mean": 1}])
        findings = compare_group_values(reference, student, {"mean": {"role": "avg"}}, {}, reference_order=True)
        self.assertEqual({issue.code: issue.path for issue in findings},
                         {"EXTRA_FIELD": "$[*]._id", "ORDER_MISMATCH": "$",
                          "WRONG_COMPUTED_VALUE": "$[label='A'].mean"})

    def test_extra_groups_require_unambiguous_shared_labels(self):
        """Require that every group in the student output can be matched to a reference group by its labels."""
        computed = {"count": {"role": "count"}}
        reference = rows([{"code": "A", "title": "First", "count": 1}])
        student = rows([{"code": "A", "count": 1}, {"code": "B", "count": 1}])
        issue, = compare_group_values(reference, student, computed, {})
        self.assertEqual((issue.code, issue.path), ("WRONG_DOCUMENT_SET", "$"))
        for candidate in (student[:1], student + student[:1]):
            with self.assertRaises(UnsupportedCase):
                compare_group_values(reference, candidate, computed, {})

    def test_limited_groups_must_be_a_subset(self):
        """Report a missing document when the student output is a strict subset of the reference groups."""
        reference = rows([{"key": "A", "n": 2}, {"key": "B", "n": 1}])
        computed = {"n": {"role": "count"}}
        issue, = compare_group_values(reference, reference[:1], computed, {}, limited=True)
        self.assertEqual((issue.code, issue.expected_count, issue.actual_count), ("MISSING_DOCUMENT", 2, 1))
        with self.assertRaises(UnsupportedCase):
            compare_group_values(reference, rows([{"key": "C", "n": 2}]), computed, {}, limited=True)

    def test_integer_alias_requires_unique_evidence_before_name_policy(self):
        """Apply the alias policy only when there is a single unambiguous evidence field for the computed metric."""
        reference = rows([{"id": "X", "total": 5}])
        computed = {"total": {"dataType": "int", "allowedAliases": ["n"]}}
        for name, code in [("n", "FIELD_NAME_MISMATCH_ACCEPTED"), ("other", "UNALLOWED_COMPUTED_FIELD_ALIAS")]:
            student = rows([{"id": "X", name: 5}])
            issue, = compare_group_values(reference, student, computed, {}, allow_aliases=True)
            self.assertEqual((issue.code, issue.field), (code, "total"))
        with self.assertRaises(UnsupportedCase):
            ambiguous = rows([{"id": "X", "n": 5, "other": 5}])
            compare_group_values(reference, ambiguous, computed, {}, allow_aliases=True)

    def test_primary_integer_metric_is_exact_without_group_labels(self):
        """Check that a primary integer metric must match exactly, and that non-integer values are rejected."""
        computed = {"n": {"dataType": "int", "isPrimaryGoal": True}}
        reference = rows([{"n": 5}])
        issue, = compare_group_values(reference, rows([{"n": 6}]), computed, {})
        self.assertEqual((issue.code, issue.field), ("WRONG_COMPUTED_VALUE", "n"))
        with self.assertRaises(UnsupportedCase):
            compare_group_values(reference, rows([{"n": 5.1}]), computed, {})

if __name__ == "__main__":
    unittest.main()
