"""Unit tests for generate_mql_expressions.py."""
import unittest
from Comparator.tools.generate_mql_expressions import expression_operands, named_arguments

class GenerateMqlExpressionsTests(unittest.TestCase):
    """Exercise extraction of expression arguments from specification definitions."""

    def test_named_arguments_extracts_roles_and_optional_arguments(self):
        """Verify that named_arguments returns the correct required arguments and roles."""
        definition = {"name": "$example", "encode": "object", "arguments": [
            {"name": "condition", "type": ["expression"]},
            {"name": "variables", "type": ["expressionMap"]},
            {"name": "label", "type": ["string"]},
            {"name": "sortBy", "type": ["int", "sortSpec", "sortBy"]},
            {"name": "optional", "type": ["expression"], "optional": "true"},]}
        required, roles = named_arguments(definition)
        self.assertEqual(required, ("condition", "variables", "label", "sortBy"))
        self.assertEqual(roles, {"condition": "expression", "variables": "fields", "label": "string",
                                 "sortBy": "sort", "optional": "expression"})

    def test_named_arguments_rejects_unknown_argument_types(self):
        """Verify that named_arguments raises an exception when an argument has an unknown type."""
        definition = {"name": "$example", "encode": "object", "arguments": [{"name": "unknown", "type": ["object"]}]}
        with self.assertRaisesRegex(ValueError, r"Unknown argument types for \$example\.unknown"):
            named_arguments(definition)

    def test_expression_operands_accepts_expression_types_and_rejects_mixed_types(self):
        """Verify that expression_operands returns True for expression types and False for mixed types."""
        expression = {"encode": "single", "arguments": [{"type": ["expression"]}]}
        typed_expression = {"encode": "array", "arguments": [{"type": [{"name": "resolvesToNumber"}]}]}
        mixed = {"encode": "array", "arguments": [{"type": ["expression", "string"]}]}
        self.assertTrue(expression_operands(expression))
        self.assertTrue(expression_operands(typed_expression))
        self.assertFalse(expression_operands(mixed))

if __name__ == "__main__":
    unittest.main()
