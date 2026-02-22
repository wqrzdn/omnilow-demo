"""
Quick pre-demo verification script.
Run this before your call to ensure everything works.
"""

import sys
from pathlib import Path


def check_files():
    """Verify all required files exist."""
    print(" Checking files...")
    required_files = [
        "omnilow_generator.py",
        "analysis.py",
        "interactive_demo.py",
        "requirements.txt",
        "README.md",
        "DEMO_SCRIPT.md",
        "CHEAT_SHEET.md",
        "omnilow/grammar.lark",
        "omnilow/generator.py",
        "omnilow/validator.py",
        "omnilow/templates.py",
        "omnilow/export.py",
        "omnilow/stats.py",
        "tests/test_generator.py",
        "tests/test_parser.py",
        "data/omnilow.jsonl",
        "data/stats.json",
    ]
    
    missing = []
    for file in required_files:
        if not Path(file).exists():
            missing.append(file)
    
    if missing:
        print(f" Missing files:")
        for f in missing:
            print(f"   - {f}")
        return False
    else:
        print(" All files present")
        return True


def check_imports():
    """Verify all imports work."""
    print("\n Checking imports...")
    try:
        import lark  # noqa: F401
        from omnilow.generator import OmnilowDataGenerator  # noqa: F401
        from omnilow.validator import validate  # noqa: F401
        from omnilow.stats import compute_stats  # noqa: F401
        from omnilow.export import load_dataset  # noqa: F401
        print(" All imports successful")
        return True
    except ImportError as e:
        print(f" Import error: {e}")
        print("   Run: pip install -r requirements.txt")
        return False


def check_tests():
    """Verify tests pass."""
    print("\n Running tests...")
    import unittest
    loader = unittest.TestLoader()
    suite = loader.discover('tests', pattern='test_*.py')
    runner = unittest.TextTestRunner(verbosity=0)
    result = runner.run(suite)
    
    if result.wasSuccessful():
        print(f" All {result.testsRun} tests passed")
        return True
    else:
        print(f" {len(result.failures)} test(s) failed")
        return False


def check_generation():
    """Test quick generation."""
    print("\n  Testing generation...")
    try:
        from omnilow.generator import OmnilowDataGenerator
        gen = OmnilowDataGenerator(seed=42)
        examples = gen.generate(n=5, complexity="balanced", validate=True)
        if len(examples) == 5:
            print(" Generation works")
            print(f"   Sample: {examples[0]['nl'][:50]}...")
            return True
        else:
            print(f" Expected 5 examples, got {len(examples)}")
            return False
    except Exception as e:
        print(f"Generation failed: {e}")
        return False


def check_validation():
    """Test validation."""
    print("\n Testing validation...")
    try:
        from omnilow.validator import validate
        
        ok1, _ = validate('FILTER(STOCKS, pe_ratio < 15)')
        ok2, _ = validate('FILTER(STOCKS pe_ratio < 15)')  # missing comma
        
        if ok1 and not ok2:
            print(" Validation works correctly")
            return True
        else:
            print(f" Validation issue: valid={ok1}, invalid={ok2}")
            return False
    except Exception as e:
        print(f"Validation failed: {e}")
        return False


def check_dataset():
    """Check existing dataset."""
    print("\n Checking dataset...")
    try:
        from omnilow.export import load_dataset
        from omnilow.stats import compute_stats
        
        examples = load_dataset("data/omnilow.jsonl")
        stats = compute_stats(examples)
        
        print(f" Dataset loaded: {len(examples)} examples")
        print(f"   Parse success: {stats['parseable_examples']}/{stats['total_examples']}")
        print(f"   Complexity: {stats['complexity_distribution']}")
        return True
    except Exception as e:
        print(f" Dataset check failed: {e}")
        return False


def main():
    print("=" * 70)
    print(" Pre-Demo Verification ".center(70))
    print("=" * 70)
    print()
    
    checks = [
        ("Files", check_files),
        ("Imports", check_imports),
        ("Tests", check_tests),
        ("Generation", check_generation),
        ("Validation", check_validation),
        ("Dataset", check_dataset),
    ]
    
    results = []
    for name, check_fn in checks:
        try:
            result = check_fn()
            results.append((name, result))
        except Exception as e:
            print(f" {name} check crashed: {e}")
            results.append((name, False))
    
    print("\n" + "=" * 70)
    print(" Summary ".center(70))
    print("=" * 70)
    print()
    
    all_passed = all(r[1] for r in results)
    
    for name, passed in results:
        status = " PASS" if passed else " FAIL"
        print(f"{status} - {name}")
    
    print()
    if all_passed:
        print(" All checks passed! You're ready for the demo.")
        print()
        print("Next steps:")
        print("  1. Review DEMO_SCRIPT.md")
        print("  2. Have CHEAT_SHEET.md open during call")
        print("  3. Run: python interactive_demo.py (optional practice)")
        print()
        return 0
    else:
        print("Some checks failed. Fix issues before the demo.")
        print()
        return 1


if __name__ == "__main__":
    sys.exit(main())
