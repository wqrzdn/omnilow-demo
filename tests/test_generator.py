import unittest
from collections import Counter

from omnilow.generator import OmnilowDataGenerator
from omnilow.validator import validate


class TestGenerator(unittest.TestCase):
    def test_generate_count(self):
        """Verify correct number of examples are generated."""
        gen = OmnilowDataGenerator(seed=7)
        examples = gen.generate(25, complexity="simple")
        self.assertEqual(len(examples), 25)

    def test_generated_parseable(self):
        """Verify generated examples have required keys."""
        gen = OmnilowDataGenerator(seed=11)
        examples = gen.generate(50, complexity="balanced")
        for item in examples:
            self.assertIn("nl", item)
            self.assertIn("omnilow", item)

    def test_seed_determinism(self):
        """Verify same seed produces identical output."""
        gen1 = OmnilowDataGenerator(seed=42)
        gen2 = OmnilowDataGenerator(seed=42)
        examples1 = gen1.generate(10)
        examples2 = gen2.generate(10)
        self.assertEqual(examples1, examples2, "Same seed must produce identical output")

    def test_validation_correctness(self):
        """Verify all generated examples parse successfully."""
        gen = OmnilowDataGenerator(seed=7)
        examples = gen.generate(100, validate=True)
        for i, ex in enumerate(examples):
            ok, err = validate(ex["omnilow"])
            self.assertTrue(ok, f"Example {i} failed: {ex['omnilow']}, error: {err}")

    def test_complexity_distribution_balanced(self):
        """Verify balanced complexity produces mixed distribution."""
        gen = OmnilowDataGenerator(seed=42)
        examples = gen.generate(300, complexity="balanced", include_meta=True)
        buckets = Counter(ex["meta"]["complexity"] for ex in examples)
        
        # Each bucket should get roughly 1/3 of examples
        self.assertGreater(buckets["simple"], 50, "Not enough simple examples")
        self.assertGreater(buckets["medium"], 50, "Not enough medium examples")
        self.assertGreater(buckets["complex"], 50, "Not enough complex examples")

    def test_complexity_simple_only(self):
        """Verify simple complexity produces only simple examples."""
        gen = OmnilowDataGenerator(seed=42)
        examples = gen.generate(50, complexity="simple", include_meta=True)
        for ex in examples:
            self.assertEqual(ex["meta"]["complexity"], "simple")

    def test_complexity_medium_only(self):
        """Verify medium complexity produces only medium examples."""
        gen = OmnilowDataGenerator(seed=42)
        examples = gen.generate(50, complexity="medium", include_meta=True)
        for ex in examples:
            self.assertEqual(ex["meta"]["complexity"], "medium")

    def test_complexity_complex_only(self):
        """Verify complex complexity produces only complex examples."""
        gen = OmnilowDataGenerator(seed=42)
        examples = gen.generate(50, complexity="complex", include_meta=True)
        for ex in examples:
            self.assertEqual(ex["meta"]["complexity"], "complex")

    def test_error_on_invalid_complexity(self):
        """Verify error handling for invalid complexity."""
        gen = OmnilowDataGenerator(seed=42)
        with self.assertRaises(ValueError):
            gen.generate(10, complexity="invalid")

    def test_error_on_negative_n(self):
        """Verify error handling for n < 0."""
        gen = OmnilowDataGenerator(seed=42)
        result = gen.generate(-5)
        self.assertEqual(result, [])

    def test_error_on_zero_n(self):
        """Verify error handling for n == 0."""
        gen = OmnilowDataGenerator(seed=42)
        result = gen.generate(0)
        self.assertEqual(result, [])

    def test_include_meta_flag(self):
        """Verify include_meta flag adds metadata to examples."""
        gen = OmnilowDataGenerator(seed=42)
        examples_without = gen.generate(5, include_meta=False)
        examples_with = gen.generate(5, include_meta=True)
        
        for ex in examples_without:
            self.assertNotIn("meta", ex)
        
        for ex in examples_with:
            self.assertIn("meta", ex)
            self.assertIn("template", ex["meta"])
            self.assertIn("complexity", ex["meta"])

    def test_error_on_invalid_domain(self):
        """Verify error handling for unsupported domain."""
        with self.assertRaises(ValueError):
            OmnilowDataGenerator(domain="healthcare")


if __name__ == "__main__":
    unittest.main()
