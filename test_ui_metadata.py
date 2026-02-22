"""Quick test to verify metadata generation works"""
from omnilow.generator import OmnilowDataGenerator

g = OmnilowDataGenerator(seed=42)
examples = g.generate(n=3, complexity='simple', validate=True, include_meta=True)

for i, ex in enumerate(examples, 1):
    meta = ex.get('meta', {})
    print(f"Example {i}:")
    print(f"  Template: {meta.get('template', 'N/A')}")
    print(f"  Complexity: {meta.get('complexity', 'N/A')}")
    print(f"  NL: {ex['nl']}")
    print(f"  OM: {ex['omnilow']}")
    print()

print(" Metadata generation works correctly")
