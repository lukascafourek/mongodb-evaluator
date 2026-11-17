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

for case_id in ('TC10_F3_correct_scalar_wrapped_as_document',
                'TC24_A3_correct_reference_tie_breaker_ignored',
                'TC29_NP5_partial_no_return_fields_truncated_nested_array',
                'TC2_010A_from_TC10_F3_correct_scalar_wrapped_as_document',
                'TC2_010B_variant_TC10_F3_correct_scalar_wrapped_as_document',
                'TC2_024A_from_TC24_A3_correct_reference_tie_breaker_ignored',
                'TC2_024B_variant_TC24_A3_correct_reference_tie_breaker_ignored',
                'TC2_029A_from_TC29_NP5_partial_no_return_fields_truncated_nested',
                'TC2_029B_variant_TC29_NP5_partial_no_return_fields_truncated_nest',
                'TC3_057_ejson_objectid_not_plain_string','TC5_008_integer_count_remains_exact',):
    QUERY_EXCEPTIONS[(case_id, 'student')] = ('parsed', ('unsupported_stage_or_argument',))

for case_id in ('TC20_F1_incorrect_invalid_output',
                'TC2_020A_from_TC20_F1_incorrect_invalid_output',
                'TC2_020B_variant_TC20_F1_incorrect_invalid_output',):
    QUERY_EXCEPTIONS[(case_id, 'student')] = ('parse_error', ())

for case_id in ('TC24_A3_correct_reference_tie_breaker_ignored',
                'TC2_024A_from_TC24_A3_correct_reference_tie_breaker_ignored',
                'TC2_024B_variant_TC24_A3_correct_reference_tie_breaker_ignored',
                'TC2_043A_from_TC43_A3_multi_incorrect_counts_enrolled_and_missin',
                'TC2_043B_variant_TC43_A3_multi_incorrect_counts_enrolled_and_miss',
                'TC43_A3_multi_incorrect_counts_enrolled_and_missing_titles',
                'TC3_057_ejson_objectid_not_plain_string',
                'TC5_008_integer_count_remains_exact',):
    QUERY_EXCEPTIONS[(case_id, 'ref')] = ('parsed', ('unsupported_stage_or_argument',))

for case_id in ('TC4_047_document_list_returned_as_strings',):
    QUERY_EXCEPTIONS[(case_id, 'student')] = ('parsed', ('unsupported_api',))

for case_id in ('TC5_006_double_absolute_near_zero',
                'TC5_007_double_relative_large_value',
                'TC5_011_double_outside_floor',):
    QUERY_EXCEPTIONS[(case_id, 'ref')] = ('parsed', ('requires_literal_pipeline',))

for case_id in ('TC5_006_double_absolute_near_zero',
                'TC5_007_double_relative_large_value',
                'TC5_011_double_outside_floor',):
    QUERY_EXCEPTIONS[(case_id, 'student')] = ('parsed', ('requires_literal_pipeline',))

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
            self.assertEqual(row['tier'], 'core')
            directory = BASIC / 'cases' / row['case_id']
            for role in ('ref', 'student'):
                with self.subTest(case=row['case_id'], role=role):
                    report = analyze_query((directory / f'{role}_query.mongodb.js').read_text())
                    expected = QUERY_EXCEPTIONS.get((row['case_id'], role))
                    self.assertEqual(report.parse_status, expected[0] if expected else 'parsed')
                    self.assertEqual(report.structural_complete, expected is None)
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
