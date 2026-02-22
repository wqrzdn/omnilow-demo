import json
from pathlib import Path
import random


def infer_format(path):
    suffix = Path(path).suffix.lower()
    if suffix == ".jsonl":
        return "jsonl"
    if suffix == ".json":
        return "json"
    if suffix == ".parquet":
        return "parquet"
    return ""


def export_dataset(examples, output_path, fmt):
    fmt = fmt or infer_format(output_path)
    if not fmt:
        raise ValueError("Could not infer format; specify --format")
    if fmt == "json":
        _write_json(examples, output_path)
    elif fmt == "jsonl":
        _write_jsonl(examples, output_path)
    elif fmt == "parquet":
        _write_parquet(examples, output_path)
    else:
        raise ValueError(f"Unsupported format: {fmt}")


def export_splits(splits, output_dir, fmt):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    for name, items in splits.items():
        path = output_dir / f"{name}.{fmt}"
        export_dataset(items, str(path), fmt)


def split_dataset(examples, seed=None):
    rng = random.Random(seed)
    items = list(examples)
    rng.shuffle(items)
    n = len(items)
    train_end = int(n * 0.8)
    val_end = int(n * 0.9)
    return {
        "train": items[:train_end],
        "val": items[train_end:val_end],
        "test": items[val_end:],
    }


def load_dataset(path, fmt=None):
    fmt = fmt or infer_format(path)
    if not fmt:
        raise ValueError("Could not infer format; specify --format")
    if fmt == "json":
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    if fmt == "jsonl":
        items = []
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                items.append(json.loads(line))
        return items
    if fmt == "parquet":
        try:
            import pyarrow.parquet as pq
        except ImportError as exc:
            raise RuntimeError("pyarrow is required for parquet input") from exc
        table = pq.read_table(path)
        return table.to_pylist()
    raise ValueError(f"Unsupported format: {fmt}")


def _write_json(examples, output_path):
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(examples, f, indent=2)


def _write_jsonl(examples, output_path):
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8", newline="\n") as f:
        for item in examples:
            f.write(json.dumps(item))
            f.write("\n")


def _write_parquet(examples, output_path):
    try:
        import pyarrow as pa
        import pyarrow.parquet as pq
    except ImportError as exc:
        raise RuntimeError("pyarrow is required for parquet output") from exc
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    table = pa.Table.from_pylist(examples)
    pq.write_table(table, output_path)
