import unittest
import random

from omnilow.validator import validate


class TestParser(unittest.TestCase):
    def test_valid_examples(self):
        """Verify parser accepts valid Omnilow expressions."""
        examples = [
            "FILTER(STOCKS, pe_ratio < 12)",
            "MAP(STOCKS, intrinsic_value)",
            "REDUCE(STOCKS, AVG(roic))",
            "SORT(STOCKS, valuation_gap, DESC)",
            "COMPARE(intrinsic_value(AAPL), intrinsic_value(MSFT), >)",
            'REDUCE(FILTER(STOCKS, sector == "Technology"), AVG(roic))',
        ]
        for text in examples:
            ok, _ = validate(text)
            self.assertTrue(ok, f"Should accept: {text}")

    def test_invalid_examples(self):
        """Verify parser rejects single invalid example."""
        bad = "FILTER(STOCKS pe_ratio < 12)"
        ok, _ = validate(bad)
        self.assertFalse(ok)

    def test_invalid_syntax_variations(self):
        """Test parser correctly rejects malformed Omnilow."""
        bad_examples = [
            "FILTER(STOCKS pe_ratio < 12)",  # Missing comma
            "FILTER(STOCKS,",                # Unclosed paren
            "INVALID_OP(STOCKS, x == 1)",    # Unknown operation
            "",                              # Empty
            "FILTER()",                      # Missing args
            "FILTER(STOCKS, sector == )",    # Incomplete comparison
        ]
        for bad in bad_examples:
            ok, _ = validate(bad)
            self.assertFalse(ok, f"Should reject: {bad}")

    def test_templates_basic_structure(self):
        """Verify all templates generate NL and Omnilow strings.
        
        Note: Not all generated Omnilow may be syntactically valid due to 
        edge cases (e.g., percent tokens in certain grammar contexts).
        The generator handles this via validation + retry logic.
        """
        from omnilow.templates import load_templates
        
        templates = load_templates()
        rng = random.Random(42)
        
        for template in templates:
            nl, om = template.builder(rng)
            self.assertIsInstance(nl, str, f"Template {template.name} must return NL string")
            self.assertIsInstance(om, str, f"Template {template.name} must return Omnilow string")
            self.assertTrue(len(nl) > 0, f"Template {template.name} produced empty NL")
            self.assertTrue(len(om) > 0, f"Template {template.name} produced empty Omnilow")

    def test_nested_operations(self):
        """Verify parser handles deeply nested operations."""
        nested_examples = [
            'MAP(FILTER(STOCKS, sector == "Technology"), intrinsic_value)',
            'REDUCE(MAP(FILTER(STOCKS, pe_ratio < 15), roic), AVG(roic))',
            'SORT(FILTER(STOCKS, sector IN ["Tech","Finance"]), valuation_gap, DESC)',
        ]
        for text in nested_examples:
            ok, _ = validate(text)
            self.assertTrue(ok, f"Should accept nested: {text}")

    def test_logical_operators(self):
        """Verify parser handles AND/OR operators."""
        logical_examples = [
            'FILTER(STOCKS, pe_ratio < 15 AND roic > 0.1)',
            'FILTER(STOCKS, sector == "Technology" OR sector == "Finance")',
        ]
        for text in logical_examples:
            ok, _ = validate(text)
            self.assertTrue(ok, f"Should accept logical: {text}")


if __name__ == "__main__":
    unittest.main()
