"""Unit tests for row comparison in the Comparator evaluation module."""
import json
import unittest
from hypothesis import given, strategies as st
from Comparator.evaluation.comparison.rows import compare, compare_visible_rows
from Comparator.evaluation.model import UnsupportedCase
from Comparator.parsing.results import parse_result

def rows(documents):
    """Parse a list of documents as a single row occurrence for comparison."""
    return parse_result(json.dumps(documents), shape="rows").occurrences

class RowComparisonTests(unittest.TestCase):
    """Check that row comparison finds the expected differences and raises exceptions for unsupported cases."""

    @given(st.lists(st.integers(-100, 100), min_size=1, max_size=12))
    def test_array_permutation_and_multiplicity(self, items):
        """Reordering an array is acceptable, but extra items are not."""
        arrays = {"defaultOrder": "ignore", "paths": {}}

        def array_rows(values):
            """Build a single row occurrence with an array field from a list of values."""
            return rows([{"id": "one", "values": values}])

        ref = array_rows(items)
        reversed_items = list(reversed(items))
        codes = [issue.code for issue in compare(ref, array_rows(reversed_items), arrays)]
        self.assertEqual(codes, [] if items == reversed_items else ["ACCEPTABLE_ARRAY_ORDER_DIFFERENCE"])
        self.assertEqual([issue.code for issue in compare(ref, array_rows(items + items[:1]), arrays)],
                         ["EXTRA_ARRAY_ITEM"])

    def test_nested_double_underscore_field(self):
        """MongoDB-style nested fields with double underscores are preserved and compared."""
        arrays = {"defaultOrder": "respect", "paths": {}}
        ref = parse_result('[{"id":"a","details":{"__value":"A"}}]', shape="rows")
        actual = parse_result('[{"id":"a","details":{"__value":"B"}}]', shape="rows")
        finding, = compare(ref.occurrences, actual.occurrences, arrays)
        self.assertEqual((finding.code, finding.field), ("WRONG_FIELD_VALUE", "details.__value"))

    def test_json_values_and_array_occurrences(self):
        """Distinguish between JSON values and array occurrences, and reject unsupported cases."""
        arrays = {"defaultOrder": "ignore", "paths": {}}

        def compare_values(a, b):
            """Compare two JSON values as single-row occurrences, returning the findings."""
            return compare(rows([a]), rows([b]), arrays)

        findings = compare_values({"x": [1, 2, 2]}, {"x": [2, 1, 2]})
        self.assertEqual([(f.code, f.path) for f in findings], [("ACCEPTABLE_ARRAY_ORDER_DIFFERENCE", "$.x")])
        for a, b in [({"x": None}, {}), ({"x": True}, {"x": 1}), ({"x": [1, 1, 2]}, {"x": [1, 2, 2]})]:
            with self.subTest(a=a, b=b), self.assertRaises(UnsupportedCase):
                compare_values(a, b)

    def test_ignored_projection_needs_visible_identity(self):
        """Reject cases where the projection is ambiguous or there are no common visible fields."""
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
        """Require that the reference result has enough rows to determine the expected projection."""
        arrays = {"defaultOrder": "ignore", "paths": {}}
        reference = rows([{"x": 1}, {"x": 1}, {"x": 2}])
        finding, = compare(reference, rows([{"x": 1}, {"x": 2}]), arrays)
        self.assertEqual((finding.code, finding.expected_count, finding.actual_count), ("MISSING_DOCUMENT", 3, 2))
        with self.assertRaises(UnsupportedCase):
            compare(reference, rows([{"x": 2}, {"x": 2}]), arrays)
        with self.assertRaises(UnsupportedCase):
            compare(rows([{"id": 1, "x": 1}, {"id": 2, "x": 1}]), rows([{"x": 1}, {"x": 1}]), arrays)
