import unittest

from spdx_expression_parser import parse_expression


class SpdxExpressionTests(unittest.TestCase):
    def test_single_license(self):
        self.assertEqual(parse_expression("MIT"), {"id": "MIT"})

    def test_and_precedes_or(self):
        result = parse_expression("MIT OR Apache-2.0 AND BSD-3-Clause")
        self.assertEqual(result["operator"], "OR")
        self.assertEqual(result["operands"][1]["operator"], "AND")

    def test_parentheses_override_precedence(self):
        result = parse_expression("(MIT OR Apache-2.0) AND BSD-3-Clause")
        self.assertEqual(result["operator"], "AND")
        self.assertEqual(result["operands"][0]["operator"], "OR")

    def test_with_exception(self):
        result = parse_expression("GPL-2.0-only WITH Classpath-exception-2.0")
        self.assertEqual(result, {"license": "GPL-2.0-only", "exception": "Classpath-exception-2.0"})

    def test_lowercase_operators(self):
        result = parse_expression("MIT or Apache-2.0 and BSD-3-Clause")
        self.assertEqual(result["operator"], "OR")
        self.assertEqual(result["operands"][1]["operator"], "AND")
        self.assertEqual(
            parse_expression("GPL-2.0-only with Classpath-exception-2.0"),
            {"license": "GPL-2.0-only", "exception": "Classpath-exception-2.0"},
        )

    def test_mixed_case_operators_are_not_reserved_spellings(self):
        with self.assertRaises(ValueError):
            parse_expression("MIT And Apache-2.0")

    def test_with_requires_single_license(self):
        with self.assertRaisesRegex(ValueError, "single license"):
            parse_expression("(MIT OR Apache-2.0) WITH Exception")

    def test_with_rejects_parenthesized_single_license(self):
        for expression in ("(MIT) WITH Classpath-exception-2.0", "((MIT)) WITH Classpath-exception-2.0"):
            with self.subTest(expression=expression), self.assertRaisesRegex(ValueError, "without parentheses"):
                parse_expression(expression)

    def test_invalid_syntax(self):
        for expression in ("", "MIT AND", "MIT OR )", "MIT/Apache"):
            with self.subTest(expression=expression), self.assertRaises(ValueError):
                parse_expression(expression)

    def test_excessive_parenthesis_nesting_is_a_syntax_error(self):
        expression = "(" * 1500 + "MIT" + ")" * 1500
        with self.assertRaisesRegex(ValueError, "nesting exceeds"):
            parse_expression(expression)


if __name__ == "__main__":
    unittest.main()
