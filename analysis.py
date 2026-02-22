import argparse
import json
import sys
from pathlib import Path

from omnilow.export import load_dataset
from omnilow.stats import compute_stats


def parse_args():
    parser = argparse.ArgumentParser(
        description="Analyze an Omnilow dataset and print stats."
    )
    parser.add_argument("--input", required=True, help="Input dataset file")
    parser.add_argument(
        "--format",
        choices=["json", "jsonl", "parquet"],
        default="",
        help="Optional format override",
    )
    parser.add_argument(
        "--output",
        default="",
        help="Optional JSON output path for stats",
    )
    return parser.parse_args()


def main():
    try:
        args = parse_args()
        
        input_path = Path(args.input)
        if not input_path.exists():
            raise FileNotFoundError(f"Input file not found: {args.input}")
        
        examples = load_dataset(args.input, args.format or None)
        
        if not examples:
            print("Warning: Dataset is empty", file=sys.stderr)
            return
        
        stats = compute_stats(examples)
        print(json.dumps(stats, indent=2, sort_keys=True))
        
        if args.output:
            with open(args.output, "w", encoding="utf-8", newline="\n") as f:
                json.dump(stats, f, indent=2, sort_keys=True)
            print(f"Stats written to {args.output}", file=sys.stderr)
            
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nInterrupted by user", file=sys.stderr)
        sys.exit(130)
    except Exception as exc:
        print(f"Unexpected error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
