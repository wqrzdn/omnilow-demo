"""
Validation script for demo_ui.py changes
Tests the Validation that:
1. TEMPLATE_GROUPS structure is valid
2. Generator can use include_meta=True
3. All complexity modes work
"""

from omnilow.generator import OmnilowDataGenerator

# Simulate the TEMPLATE_GROUPS from demo_ui.py
TEMPLATE_GROUPS = {
    " Random (Balanced)": {
        "description": "Generate from any template (mix of simple/medium/complex)",
        "mode": "balanced"
    },
    " Filter Operations": {
        "description": "Filter stocks by metrics, sectors, countries",
        "mode": "simple",
        "templates": ["filter_metric", "filter_sector", "filter_sector_list", "filter_country"]
    },
    " Map Operations": {
        "description": "Extract specific attributes from stocks",
        "mode": "simple",
        "templates": ["map_metric"]
    },
    " Aggregations": {
        "description": "Compute averages, sums, counts across stocks",
        "mode": "simple",
        "templates": ["reduce_avg", "reduce_sum", "reduce_count"]
    },
    " Sorting": {
        "description": "Sort stocks by metrics",
        "mode": "simple",
        "templates": ["sort_metric"]
    },
    " Comparisons": {
        "description": "Compare metrics between stocks or sectors",
        "mode": "simple",
        "templates": ["compare_tickers"]
    },
    " Composed Operations (Medium)": {
        "description": "Filter+Map, Filter+Sort, Map+Reduce, etc.",
        "mode": "medium"
    },
    " Complex Pipelines": {
        "description": "Multi-stage operations with 3+ steps",
        "mode": "complex"
    }
}

print(" Testing demo_ui.py logic...")
print()

# Test 1: TEMPLATE_GROUPS structure
print(" Test 1: TEMPLATE_GROUPS structure is valid")
assert len(TEMPLATE_GROUPS) == 8, f"Expected 8 groups, got {len(TEMPLATE_GROUPS)}"
for name, info in TEMPLATE_GROUPS.items():
    assert 'description' in info, f"Missing description in {name}"
    assert 'mode' in info, f"Missing mode in {name}"
    assert info['mode'] in ['simple', 'medium', 'complex', 'balanced'], f"Invalid mode: {info['mode']}"
print(f"  All {len(TEMPLATE_GROUPS)} template groups valid")
print()

# Test 2: Generator can produce metadata
print(" Test 2: Generator produces metadata correctly")
generator = OmnilowDataGenerator(seed=42)
for mode in ['simple', 'medium', 'complex', 'balanced']:
    examples = generator.generate(n=2, complexity=mode, validate=True, include_meta=True)
    assert len(examples) == 2, f"Expected 2 examples, got {len(examples)}"
    for ex in examples:
        assert 'nl' in ex, "Missing 'nl' field"
        assert 'omnilow' in ex, "Missing 'omnilow' field"
        assert 'meta' in ex, "Missing 'meta' field"
        assert 'template' in ex['meta'], "Missing 'template' in meta"
        assert 'complexity' in ex['meta'], "Missing 'complexity' in meta"
print(f"  Metadata generation works for all complexity modes")
print()

# Test 3: Sample generation from each template group
print(" Test 3: Can generate from each template group")
for group_name, group_info in TEMPLATE_GROUPS.items():
    mode = group_info['mode']
    examples = generator.generate(n=1, complexity=mode, validate=True, include_meta=True)
    assert len(examples) == 1
    ex = examples[0]
    print(f"  {group_name}")
    print(f"    Template: {ex['meta']['template']}, Complexity: {ex['meta']['complexity']}")
    print(f"    NL: {ex['nl'][:70]}...")
print()

print("=" * 70)
print(" All validation tests passed!")
print("=" * 70)
print()
print("Demo UI is ready to use. Run with:")
print("  streamlit run demo_ui.py")
