"""Selected source fixtures and transport checks."""
import csv
import json
from pathlib import Path
import unittest
from Comparator.parsing.queries import analyze_query
from Comparator.parsing.results import parse_value, ResultParseError

BASIC = Path(__file__).resolve().parents[2] / 'BasicTests'
# Some fixtures are known to be malformed or to require unsupported query features.
# The exceptions below are expected parser limitations for selected fixtures in the parser tests.
# Each exception is keyed by (case_id, role) and maps to a tuple of (parse_status, limitations).
QUERY_EXCEPTIONS = {}
for case_id in ('TC20_F1_incorrect_invalid_output',
                'TC2_020A_from_TC20_F1_incorrect_invalid_output',
                'TC2_020B_variant_TC20_F1_incorrect_invalid_output',):
    QUERY_EXCEPTIONS[(case_id, 'student')] = ('parse_error', ())
for case_id in ('TC5_037_unsupported_required_analysis',
                'TC5_038_unsupported_irrelevant_analysis',):
    QUERY_EXCEPTIONS[(case_id, 'student')] = ('parsed', ('requires_one_direct_query_expression',))
# The following fixtures are known to require EJSON support for numeric wrappers and other BSON types.
EJSON_CASES = {'TC3_055_ejson_long_exact_large_integer',
               'TC3_056_ejson_long_no_lossy_float_equality',
               'TC3_057_ejson_objectid_not_plain_string',
               'TC4_014_date_timezone_same_instant',
               'TC4_015_date_millisecond_difference',
               'TC4_016_date_returned_as_string',
               'TC4_017_decimal_sum_exact',
               'TC4_018_decimal_sum_wrong_value',
               'TC5_006_double_absolute_near_zero',
               'TC5_007_double_relative_large_value',
               'TC5_011_double_outside_floor',}

class SelectedFixtureParserTests(unittest.TestCase):
    """Check selection boundaries, syntax facts and typed stored transports."""

    def test_core_queries_and_saved_results(self):
        """Check that selected fixtures parse without unexpected errors or unsupported features."""
        with (BASIC / 'prototype_selection.csv').open() as stream:
            rows = list(csv.DictReader(stream))
        selected = {r['case_id'] for r in rows}
        self.assertTrue({key[0] for key in QUERY_EXCEPTIONS} <= selected)
        self.assertTrue(EJSON_CASES <= selected)
        for row in rows:
            directory = BASIC / 'cases' / row['case_id']
            for role in ('ref', 'student'):
                with self.subTest(case=row['case_id'], role=role):
                    report = analyze_query((directory / f'{role}_query.mongodb.js').read_text())
                    expected = QUERY_EXCEPTIONS.get((row['case_id'], role))
                    self.assertEqual(report.parse_status, expected[0] if expected else 'parsed')
                    if report.parse_status == "parse_error":
                        self.assertTrue(report.error_spans)
                    else:
                        self.assertEqual(report.syntax_tree["type"], "Program")
                    self.assertEqual(report.structural_complete, expected is None)
                    self.assertEqual(report.operators_complete, expected is None)
                    self.assertEqual(report.limitations, expected[1] if expected else ())
            for name in ('ref_result.out', 'stud_result.out'):
                with self.subTest(case=row['case_id'], file=name):
                    text = (directory / name).read_text()
                    if row['acceptance_mode'] == 'invalid_output_contract' and name == 'stud_result.out':
                        with self.assertRaises(ResultParseError):
                            parse_value(text, format='json')
                    else:
                        mode = 'ejson' if row['case_id'] in EJSON_CASES else 'json'
                        parse_value(text, format=mode)

    def test_selected_nested_operators_and_sort_keys(self):
        """Check that selected fixtures have expected nested operators and sort keys."""
        cases = BASIC / "cases"
        reports = {}
        for case in ("TC3_035_forbidden_operator_only_literal", "TC4_025_forbidden_operator_only_comment",
                     "TC24_A3_correct_reference_tie_breaker_ignored"):
            reports[case] = analyze_query((cases / case / "student_query.mongodb.js").read_text())
        self.assertIs(reports["TC3_035_forbidden_operator_only_literal"].command_presence("$function"), False)
        comment = reports["TC4_025_forbidden_operator_only_comment"]
        self.assertIs(comment.command_presence("$function"), False)
        self.assertIs(comment.command_presence("$sum"), True)
        sort, = reports["TC24_A3_correct_reference_tie_breaker_ignored"].sorts
        self.assertEqual(sort.fields, (("passedCount", -1), ("title", -1)))

    def test_selected_command_policies_have_structural_evidence(self):
        """Additional fixtures must not need unknown command-presence facts."""
        with (BASIC / 'prototype_selection.csv').open() as stream:
            rows = list(csv.DictReader(stream))
        for row in rows:
            if row['acceptance_mode'] == 'invalid_output_contract':
                continue  # Rejecting invalid output is not a command-presence fact.
            directory = BASIC / 'cases' / row['case_id']
            config = json.loads((directory / 'comparison.json').read_text())
            policy = config.get('policy', {})
            report = analyze_query((directory / 'student_query.mongodb.js').read_text())
            for command in policy.get('requiredCommands', []) + policy.get('forbiddenCommands', []):
                with self.subTest(case=row['case_id'], command=command):
                    self.assertIsNotNone(report.command_presence(command))

if __name__ == '__main__':
    unittest.main()
