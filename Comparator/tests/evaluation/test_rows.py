"""Unit tests for row comparison in the Comparator evaluation module."""
import unittest
from hypothesis import given, strategies as st
from Comparator.evaluation.comparison.rows import compare, compare_scalar_result, compare_visible_rows
from Comparator.evaluation.comparison.windows import WindowFacts, compare_window
from Comparator.evaluation.model import UnsupportedCase
from Comparator.parsing.results import parse_result
from Comparator.tests.evaluation.fixtures import rows

class RowComparisonTests(unittest.TestCase):
    """Check that row comparison finds the expected differences and raises exceptions for unsupported cases."""

    def test_complementary_columns_must_cover_every_row_once(self):
        """Combine two complementary columns to cover every row once, or raise an exception."""
        reference = rows([{"id": "A", "name": "a"}, {"id": "B", "full name": "b"}])
        student = rows([{"id": "A"}, {"id": "B"}])
        issue, = compare(reference, student, {})
        self.assertEqual((issue.code, issue.path), ("MISSING_FIELD", "$[*].name or $[*]['full name']"))
        with self.assertRaises(UnsupportedCase):
            compare(reference + rows([{"id": "C"}]), student + rows([{"id": "C"}]), {})

    def test_window_diagnostics_require_both_results_to_match_their_slices(self):
        """Reject a skip diagnosis if either result disagrees with its expected slice."""
        config = {"window": {"skip": 1, "limit": 1}, "order": {"mode": "ignore"},
                  "arrays": {"defaultOrder": "respect", "paths": {}}}
        reference = WindowFacts("c", b"prefix", (("id", 1),), 1, 1)
        student = WindowFacts("c", b"prefix", (("id", 1),), 2, 1)
        full = parse_result('[{"id":1},{"id":2},{"id":3}]', shape="rows")
        middle = parse_result('[{"id":2}]', shape="rows")
        last = parse_result('[{"id":3}]', shape="rows")
        findings = compare_window(config, reference, student, middle, last, full)
        self.assertEqual([finding.code for finding in findings], ["WRONG_SKIP_VALUE"])
        for ref, actual in ((last, last), (middle, middle)):
            with self.assertRaises(UnsupportedCase):
                compare_window(config, reference, student, ref, actual, full)

    def test_numeric_wrapper_requires_its_own_shape_permission(self):
        """Each shape of result (scalar, document, rows) has its own permission in the policy."""
        expected = parse_result("0", shape="scalar")
        for shape, text, option in [("document", '{"count":0}', "acceptSingleNumericFieldDocument"),
                                    ("rows", '[{"count":0}]', "acceptSingleElementArrayWithNumericField")]:
            actual = parse_result(text, shape=shape)
            for allowed in (False, True):
                with self.subTest(shape=shape, allowed=allowed):
                    policy = {"acceptSingleNumericFieldDocument": not allowed,
                              "acceptSingleElementArrayWithNumericField": not allowed, option: allowed}
                    findings = compare_scalar_result(expected, actual, policy)
                    self.assertEqual([f.code for f in findings], [] if allowed else ["RESULT_SHAPE_MISMATCH"])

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

    def test_document_array_subset_preserves_duplicate_occurrences(self):
        """One document in an array can be a subset of another, and duplicate occurrences are preserved."""
        arrays = {"defaultOrder": "ignore", "paths":
            {"items": {"completeness": "allowSubsetAsPartial", "subsetWeight": 0.6}}}
        ref = rows([{"id": "a", "items": [{"n": 1}, {"n": 1}, {"n": 2}]}])
        actual = rows([{"id": "a", "items": [{"n": 2}, {"n": 1}]}])
        issue, = compare(ref, actual, arrays)
        self.assertEqual((issue.code, issue.weight_override), ("NESTED_ARRAY_TRUNCATED", 0.6))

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

    def test_visible_arrays_are_paired_by_scalar_identity(self):
        """Arrays of documents are compared by the scalar identity of their visible fields."""
        arrays = {"defaultOrder": "ignore", "paths": {}}
        reference = rows([{"id": 1, "tags": ["a", "a"]}, {"id": 2, "tags": ["b"]}])
        student = rows([{"id": 2, "tags": ["b"]}, {"id": 1, "tags": ["a"]}])
        issues = compare_visible_rows(reference, student, arrays)
        self.assertEqual([(issue.code, issue.path) for issue in issues],
                         [("NESTED_ARRAY_TRUNCATED", "tags"), ("ACCEPTABLE_ORDER_DIFFERENCE", None)])
        ambiguous = rows([{"id": 1, "tags": ["a"]}, {"id": 1, "tags": ["b"]}])
        with self.assertRaises(UnsupportedCase):
            compare_visible_rows(ambiguous, ambiguous, arrays)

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

if __name__ == "__main__":
    unittest.main()
