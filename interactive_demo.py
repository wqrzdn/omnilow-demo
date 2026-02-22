"""
Interactive demo script for live presentation.
Shows examples, validates custom input, and demonstrates key features.
"""

import json
import random
from pathlib import Path

from omnilow.export import load_dataset
from omnilow.validator import validate
from omnilow.stats import compute_stats, complexity_from_tree
from omnilow.grammar import get_parser


def print_banner():
    print("=" * 70)
    print(" Omnilow Synthetic Data Generator - Interactive Demo ".center(70))
    print("=" * 70)
    print()


def show_random_examples(examples, n=5):
    """Display random examples from the dataset."""
    print(f"Showing {n} random examples from dataset:\n")
    random.seed(42)
    sample = random.sample(examples, min(n, len(examples)))
    
    for i, ex in enumerate(sample, 1):
        print(f"Example {i}:")
        print(f"  NL:      {ex['nl']}")
        print(f"  Omnilow: {ex['omnilow']}")
        
        # Show complexity
        try:
            parser = get_parser()
            tree = parser.parse(ex['omnilow'])
            complexity = complexity_from_tree(tree)
            print(f"  Complexity: {complexity['bucket']} (depth={complexity['max_depth']}, ops={complexity['op_count']})")
        except:
            pass
        print()


def show_examples_by_complexity(examples):
    """Show one example for each complexity level."""
    print("Examples by Complexity:\n")
    
    parser = get_parser()
    complexity_examples = {"simple": None, "medium": None, "complex": None}
    
    for ex in examples:
        try:
            tree = parser.parse(ex["omnilow"])
            complexity = complexity_from_tree(tree)
            bucket = complexity["bucket"]
            if complexity_examples[bucket] is None:
                complexity_examples[bucket] = ex
            if all(v is not None for v in complexity_examples.values()):
                break
        except:
            pass
    
    for bucket in ["simple", "medium", "complex"]:
        ex = complexity_examples[bucket]
        if ex:
            print(f"{bucket.upper()}:")
            print(f"  NL:      {ex['nl']}")
            print(f"  Omnilow: {ex['omnilow']}")
            print()


def show_dataset_stats(examples):
    """Show dataset statistics."""
    print("Dataset Statistics:\n")
    stats = compute_stats(examples)
    
    print(f"Total Examples: {stats['total_examples']}")
    print(f"Valid Examples: {stats['parseable_examples']} ({stats['parseable_examples']/stats['total_examples']*100:.1f}%)")
    print(f"Parse Errors: {stats['parse_errors']}")
    print()
    
    print("Complexity Distribution:")
    total = stats['total_examples']
    for bucket, count in sorted(stats['complexity_distribution'].items()):
        pct = count / total * 100
        bar = "█" * int(pct / 2)
        print(f"  {bucket:8s}: {count:5d} ({pct:5.1f}%) {bar}")
    print()
    
    print("Token Statistics:")
    print(f"  NL tokens:      min={stats['nl_tokens']['min']}, max={stats['nl_tokens']['max']}, mean={stats['nl_tokens']['mean']:.1f}")
    print(f"  Omnilow tokens: min={stats['omnilow_tokens']['min']}, max={stats['omnilow_tokens']['max']}, mean={stats['omnilow_tokens']['mean']:.1f}")
    print(f"  Ratio (Omnilow/NL): {stats['omnilow_tokens']['mean'] / stats['nl_tokens']['mean']:.2f}x")
    print()


def interactive_validator():
    """Let user test Omnilow expressions."""
    print("Interactive Validator\n")
    print("Test Omnilow expressions (press Enter with empty input to skip):\n")
    
    examples = [
        'FILTER(STOCKS, pe_ratio < 15)',
        'MAP(STOCKS, intrinsic_value)',
        'REDUCE(STOCKS, AVG(roic))',
        'SORT(STOCKS, market_cap, DESC)',
        'COMPARE(intrinsic_value(AAPL), intrinsic_value(MSFT), >)',
        'REDUCE(MAP(FILTER(STOCKS, sector == "Technology"), roic), AVG(roic))',
    ]
    
    print("Pre-loaded examples (try these):")
    for i, ex in enumerate(examples, 1):
        print(f"  {i}. {ex}")
    print()
    
    while True:
        user_input = input("Enter Omnilow expression (or number 1-6, or empty to skip): ").strip()
        
        if not user_input:
            break
        
        # Check if it's a number
        if user_input.isdigit():
            idx = int(user_input) - 1
            if 0 <= idx < len(examples):
                user_input = examples[idx]
            else:
                print("Invalid number\n")
                continue
        
        ok, err = validate(user_input)
        if ok:
            print("VALID\n")
            try:
                parser = get_parser()
                tree = parser.parse(user_input)
                complexity = complexity_from_tree(tree)
                print(f"   Complexity: {complexity['bucket']} (depth={complexity['max_depth']}, ops={complexity['op_count']})")
            except:
                pass
        else:
            print(f"INVALID: {err}\n")
        print()


def show_grammar_features():
    """Show supported Omnilow features."""
    print("Supported Omnilow Features:\n")
    features = {
        "FILTER": "Filter collections by predicates",
        "MAP": "Extract/transform attributes",
        "REDUCE": "Aggregate with AVG, SUM, MIN, MAX, COUNT, TOPK, BOTTOMK",
        "SORT": "Order by attribute (ASC/DESC)",
        "COMPARE": "Pairwise comparison of values",
        "Logical Ops": "AND, OR, NOT",
        "Comparisons": "==, !=, <, >, <=, >=",
        "IN operator": "Check membership in lists",
        "Nesting": "Arbitrary composition of operations",
    }
    for feature, desc in features.items():
        print(f"  • {feature:15s} - {desc}")
    print()


def show_finance_domain():
    """Show finance domain coverage."""
    print("Finance Domain Coverage:\n")
    print("Metrics (10 total):")
    metrics = [
        "P/E ratio", "Market cap", "Revenue growth", "Debt-to-equity ratio",
        "Free cash flow", "ROIC", "Gross margin", "Valuation gap",
        "Earnings growth", "Intrinsic value"
    ]
    for metric in metrics:
        print(f"  • {metric}")
    print()
    
    print("Sectors: Technology, Healthcare, Financials, Energy, Industrials, Consumer Staples")
    print("Countries: USA, Canada, UK")
    print("Tickers: AAPL, MSFT, GOOG, AMZN, NVDA, BRK_B, JPM, JNJ")
    print()


def main():
    print_banner()
    
    # Load dataset
    dataset_path = Path("data/omnilow.jsonl")
    if not dataset_path.exists():
        print("Dataset not found at data/omnilow.jsonl")
        print("   Run: python omnilow_generator.py --n 10000 --output data/omnilow.jsonl")
        return
    
    print("Loading dataset...")
    examples = load_dataset(str(dataset_path))
    print(f"Loaded {len(examples)} examples\n")
    print()
    
    # Menu
    while True:
        print("-" * 70)
        print("Demo Options:")
        print("  1. Show random examples (5)")
        print("  2. Show examples by complexity")
        print("  3. Show dataset statistics")
        print("  4. Interactive validator (test Omnilow expressions)")
        print("  5. Show supported Omnilow features")
        print("  6. Show finance domain coverage")
        print("  7. Run all demos")
        print("  0. Exit")
        print("-" * 70)
        
        choice = input("\nSelect option (0-7): ").strip()
        print()
        
        if choice == "1":
            show_random_examples(examples)
        elif choice == "2":
            show_examples_by_complexity(examples)
        elif choice == "3":
            show_dataset_stats(examples)
        elif choice == "4":
            interactive_validator()
        elif choice == "5":
            show_grammar_features()
        elif choice == "6":
            show_finance_domain()
        elif choice == "7":
            show_random_examples(examples, n=3)
            print()
            show_examples_by_complexity(examples)
            print()
            show_dataset_stats(examples)
            print()
            show_grammar_features()
            print()
            show_finance_domain()
            print()
            print("Tip: Try option 4 for interactive validation!")
        elif choice == "0":
            print("Demo complete. Good luck with your presentation!")
            break
        else:
            print("Invalid option\n")
        
        print()


if __name__ == "__main__":
    main()
