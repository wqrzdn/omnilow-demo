import argparse
import json
import sys
from pathlib import Path

from omnilow.export import export_dataset, export_splits, split_dataset
from omnilow.generator import OmnilowDataGenerator
from omnilow.stats import compute_stats


def parse_args():
    parser = argparse.ArgumentParser(
        description="Generate synthetic NL <-> Omnilow training pairs."
    )
    parser.add_argument("--n", type=int, default=1000, help="Number of examples to generate")
    parser.add_argument(
        "--output",
        default="data/omnilow.jsonl",
        help="Output file path for non-split export",
    )
    parser.add_argument(
        "--format",
        choices=["json", "jsonl", "parquet"],
        default="jsonl",
        help="Output format",
    )
    parser.add_argument(
        "--split",
        action="store_true",
        help="Write train/val/test splits (80/10/10)",
    )
    parser.add_argument(
        "--output-dir",
        default="data",
        help="Output directory for split export",
    )
    parser.add_argument("--domain", default="finance", help="Generation domain")
    parser.add_argument(
        "--complexity",
        choices=["simple", "medium", "complex", "balanced"],
        default="balanced",
        help="Complexity distribution",
    )
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    parser.add_argument(
        "--no-validate",
        action="store_true",
        help="Skip Omnilow parser validation",
    )
    parser.add_argument(
        "--include-meta",
        action="store_true",
        help="Include template metadata in each example",
    )
    parser.add_argument(
        "--max-attempts",
        type=int,
        default=10,
        help="Max attempts per example before failing",
    )
    parser.add_argument(
        "--stats-out",
        default="",
        help="Optional path to write dataset stats as JSON",
    )
    return parser.parse_args()


def main():
    try:
        args = parse_args()
        if args.n <= 0:
            raise ValueError("--n must be positive")

        generator = OmnilowDataGenerator(domain=args.domain, seed=args.seed)
        
        print(f"Generating {args.n} examples (complexity={args.complexity}, seed={args.seed})...")
        examples = generator.generate(
            n=args.n,
            complexity=args.complexity,
            validate=not args.no_validate,
            include_meta=args.include_meta,
            max_attempts=args.max_attempts,
        )

        if args.split:
            splits = split_dataset(examples, seed=args.seed)
            export_splits(splits, args.output_dir, args.format)
            output_target = args.output_dir
        else:
            export_dataset(examples, args.output, args.format)
            output_target = args.output

        if args.stats_out:
            stats = compute_stats(examples)
            stats_path = Path(args.stats_out)
            stats_path.parent.mkdir(parents=True, exist_ok=True)
            stats_path.write_text(json.dumps(stats, indent=2, sort_keys=True))

        print(f"Generated {len(examples)} examples -> {output_target} ({args.format})")
        if args.stats_out:
            print(f"Stats written to {args.stats_out}")
            
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
    except RuntimeError as exc:
        print(f"Generation failed: {exc}", file=sys.stderr)
        print("Try increasing --max-attempts or reducing --n", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nInterrupted by user", file=sys.stderr)
        sys.exit(130)
    except Exception as exc:
        print(f"Unexpected error: {exc}", file=sys.stderr)
        print("This is a bug. Please report it with the above error message.", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
