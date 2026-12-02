"""Unit tests for strict JSON/EJSON parsing and typed result shapes."""
import unittest
import json
import math
from decimal import Decimal
from bson import Binary, Code, Decimal128, Int64, ObjectId, Regex, Timestamp, json_util
from bson.datetime_ms import DatetimeMS
from Comparator.values import Kind
from Comparator.parsing.results import ResultLimitError, ResultParseError, parse_bson_rows, parse_result, parse_value

class ResultParserTests(unittest.TestCase):
    """Check typed JSON/EJSON decoding and result shapes."""

    def test_live_and_canonical_rows_agree(self):
        """Compare typed values and pointers from live BSON and equivalent canonical EJSON."""
        row = {"z": [True, None, 3, Int64(3), 2**40, -0.0, Decimal128("1.230"),
                     ObjectId("507f1f77bcf86cd799439011"), DatetimeMS(2**63 - 1)],
               "a/~": ["ž😀", Binary(b"x", 128), Regex("a", "im"), Timestamp(10, 2),
                       Code("x", {"i": 1}), Int64(5)]}
        text = json_util.dumps([row, row], json_options=json_util.CANONICAL_JSON_OPTIONS)
        self.assertEqual(parse_bson_rows(iter([row, row])), parse_result(text, shape="rows", format="ejson"))
        for special in (Decimal128("-NaN"), Decimal128("sNaN"), float("nan")):
            rows = [{"x": special}]
            stored = json_util.dumps(rows, json_options=json_util.CANONICAL_JSON_OPTIONS)
            actual = parse_bson_rows(rows).occurrences[0].field("x")
            expected = parse_result(stored, shape="rows", format="ejson").occurrences[0].field("x")
            self.assertFalse(actual.supported)
            self.assertEqual((actual.kind, str(actual.data)), (expected.kind, str(expected.data)))

    def test_live_cursor_limits(self):
        """Check row and byte boundaries while consuming a live cursor."""
        row = {"x/~": ["ž😀", {}, Int64(2), Binary(b"a"), {"$numberInt": "4"}]}
        size = 2 + 2 * (1 + len(json_util.dumps(row, json_options=json_util.CANONICAL_JSON_OPTIONS)))
        self.assertEqual(len(parse_bson_rows([row, row], max_bytes=size, max_rows=2).occurrences), 2)
        with self.assertRaises(ResultLimitError):
            parse_bson_rows([row, row], max_bytes=size - 1)
        with self.assertRaises(ResultLimitError):
            parse_bson_rows([row, row], max_rows=1)
        self.assertEqual(parse_bson_rows([], max_bytes=2, max_rows=0).occurrences, ())
        parse_bson_rows([{"x": [1]}], max_depth=3)
        with self.assertRaisesRegex(ResultParseError, "nesting"):
            parse_bson_rows([{"x": [1]}], max_depth=2)

    def test_live_documents_with_ejson_keys(self):
        """Distinguish live documents containing EJSON keys from BSON scalars."""
        wrapped = {"$numberInt": "4"}
        document, number = parse_bson_rows([{"x": wrapped}, {"x": 4}]).occurrences
        value = document.field("x")
        self.assertEqual(value.kind, Kind.DOCUMENT)
        self.assertEqual(value.field("$numberInt").data, "4")
        self.assertEqual(number.field("x").kind, Kind.INT32)
        stored = parse_value('{"$numberInt":"4"}', format="ejson")
        self.assertEqual((stored.kind, stored.data), (Kind.INT32, 4))
        row = {"$date": [wrapped], "$binary": "ordinary field"}
        parsed, = parse_bson_rows([row]).occurrences
        self.assertEqual([key for key, _ in parsed.data], list(row))
        nested = parsed.field("$date").data[0].field("$numberInt")
        self.assertEqual((nested.kind, nested.pointer), (Kind.STRING, "/0/$date/0/$numberInt"))

    def test_plain_numbers_preserve_precision_without_claiming_bson_type(self):
        """Preserve JSON numeric precision without assuming a BSON type."""
        v = parse_value('[9007199254740993,0.12345678901234567890123456789,1e-50]')
        self.assertEqual([x.data for x in v.data], [Decimal('9007199254740993'),
                                                    Decimal('0.12345678901234567890123456789'), Decimal('1e-50')])
        self.assertTrue(all(x.kind == Kind.JSON_NUMBER for x in v.data))

    def test_bson_numeric_tags_and_limits(self):
        """Decode supported numeric wrappers within their valid ranges."""
        samples = [('$numberInt', '-2147483648', Kind.INT32),
                   ('$numberInt', '2147483647', Kind.INT32),
                   ('$numberLong', '-9223372036854775808', Kind.INT64),
                   ('$numberLong', '9223372036854775807', Kind.INT64),
                   ('$numberDouble', '1.25', Kind.DOUBLE),
                   ('$numberDecimal', '12345678901234567890.12345678901234', Kind.DECIMAL128)]
        for tag, number, kind in samples:
            with self.subTest(tag=tag, number=number):
                v = parse_value(json.dumps({tag: number}), format='ejson')
                self.assertEqual(v.kind, kind)
                self.assertEqual(Decimal(str(v.data)), Decimal(number))

    def test_invalid_numeric_wrappers(self):
        """Reject malformed and out-of-range numeric wrappers."""
        for text in ['{"$numberInt":"2147483648"}', '{"$numberLong":"9223372036854775808"}',
                     '{"$numberInt":"1.5"}', '{"$numberInt":true}', '{"$numberLong":1}', '{"$numberDouble":"1e9999"}',
                     '{"$numberDouble":"garbage"}', '{"$numberDecimal":"not a number"}']:
            with self.subTest(text=text), self.assertRaises(ResultParseError):
                parse_value(text, format='ejson')

    def test_nonfinite_ejson_values_are_retained_but_unsupported(self):
        """Retain non-finite values without marking them supported."""
        for tag in ['$numberDouble', '$numberDecimal']:
            for text in ['NaN', 'Infinity', '-Infinity']:
                v = parse_value('{"' + tag + '":"' + text + '"}', format='ejson')
                self.assertFalse(v.supported)

    def test_negative_zero_is_preserved(self):
        """Keep the sign bit of a negative Double zero."""
        v = parse_value('{"$numberDouble":"-0.0"}', format='ejson')
        self.assertEqual(math.copysign(1, v.data), -1)

    def test_bool_null_missing_and_array_are_distinct(self):
        """Distinguish booleans, nulls, missing fields, and arrays."""
        v = parse_value('{"b":true,"n":null,"a":[],"one":1}')
        self.assertEqual([v.field(x).kind for x in ['b', 'n', 'a', 'one', 'absent']],
                         [Kind.BOOLEAN, Kind.NULL, Kind.ARRAY, Kind.JSON_NUMBER, Kind.MISSING])

    def test_occurrences_order_and_pointer_escaping(self):
        """Preserve duplicate occurrences and escape JSON Pointer paths."""
        v = parse_value('{"a/b~":[{"x":1},{"x":1}]}').field('a/b~')
        self.assertEqual([x.pointer for x in v.data], ['/a~1b~0/0', '/a~1b~0/1'])
        self.assertEqual(len(v.data), 2)
        self.assertEqual(v.data[0].field('x').pointer, '/a~1b~0/0/x')
        self.assertEqual(v.data[0].field('missing').pointer, '/a~1b~0/0/missing')

    def test_dates_objectids_and_full_date_range(self):
        """Decode dates and object IDs while rejecting invalid payloads."""
        a = parse_value('{"$date":"1970-01-01T00:00:00.001Z"}', format='ejson')
        b = parse_value('{"$date":{"$numberLong":"1"}}', format='ejson')
        self.assertEqual((a.kind, a.data), (b.kind, b.data))
        self.assertEqual(parse_value('{"$date":{"$numberLong":"9223372036854775807"}}',
                                     format='ejson').data, 9223372036854775807)
        self.assertEqual(str(parse_value('{"$oid":"507f1f77bcf86cd799439011"}',
                                         format='ejson').data), '507f1f77bcf86cd799439011')
        for raw in ['{"$oid":"bad"}', '{"$date":"bad"}', '{"$date":0}', '{"$date":{"$numberInt":"0"}}']:
            with self.subTest(raw=raw), self.assertRaises(ResultParseError):
                parse_value(raw, format='ejson')

    def test_format_is_explicit_and_wrapper_extras_rejected(self):
        """Only interpret dollar-prefixed wrappers in EJSON mode."""
        text = '{"$numberInt":"3","other":1}'
        self.assertEqual(parse_value(text).kind, Kind.DOCUMENT)
        with self.assertRaises(ResultParseError):
            parse_value(text, format='ejson')
        # Dollar-prefixed BSON names are ordinary fields in JSON mode.
        self.assertEqual(parse_value('{"$date":"text"}').field('$date').data, 'text')

    def test_unsupported_bson_tag_is_not_coerced(self):
        """Preserve an unsupported BSON wrapper without guessing its value."""
        v = parse_value('{"$binary":{"base64":"AA==","subType":"00"}}', format='ejson')
        self.assertEqual(v.kind, Kind.UNSUPPORTED)
        self.assertFalse(v.supported)
        self.assertEqual(v.data.field('$binary').kind, Kind.DOCUMENT)

    def test_invalid_transport_and_duplicates(self):
        """Reject invalid JSON and duplicate object keys."""
        for text in ['{', '[1,]', 'NaN', 'Infinity', '{"x":1,"x":2}',
                     '{"a":{"x":1,"x":2}}', '{"$numberInt":"1","$numberInt":"2"}']:
            with self.subTest(text=text), self.assertRaises(ResultParseError):
                parse_value(text, format='ejson')

    def test_resource_limits(self):
        """Enforce byte and nesting limits before accepting a value."""
        with self.assertRaises(ResultParseError):
            parse_value('"žž"', max_bytes=5)
        with self.assertRaises(ResultParseError):
            parse_value('[[[0]]]', max_depth=2)
        self.assertEqual(parse_value('[[0]]', max_depth=2).kind, Kind.ARRAY)
        with self.assertRaises(ValueError):
            parse_value('0', max_depth=0)

    def test_shape_normalization_preserves_nested_arrays(self):
        """Respect trusted result shapes without flattening nested arrays."""
        rows = parse_result('[{"a":[1,2]},{"a":[1,2]}]', shape='rows')
        self.assertEqual(len(rows.occurrences), 2)
        self.assertEqual(rows.occurrences[0].field('a').kind, Kind.ARRAY)
        self.assertEqual(len(parse_result('{"a":1}', shape='document').occurrences), 1)
        self.assertEqual(parse_result('null', shape='document').occurrences, ())
        self.assertEqual(parse_result('11', shape='scalar').scalar.data, 11)
        self.assertEqual(parse_result('[]', shape='rows').occurrences, ())
        for text, shape in [('{}', 'rows'), ('[1]', 'rows'), ('[]', 'document'), ('{"n":1}', 'scalar')]:
            with self.subTest(text=text, shape=shape), self.assertRaises(ResultParseError):
                parse_result(text, shape=shape)

if __name__ == '__main__':
    unittest.main()
