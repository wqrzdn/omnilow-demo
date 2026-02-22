# Omnilow Synthetic Data Generator

I built this synthetic data generator to create paired Natural Language ↔ Omnilow training examples for the finance domain. The goal was simple: generate 10,000 semantically correct training pairs for teaching LLMs to translate between natural language and Omnilow query language.

**Built for my application to the LLM Engineer role at Omnilow AI Ventures.**

## The Problem I Solved

Training LLMs to translate natural language to structured query languages requires thousands of paired examples. The challenge? Ensuring every pair is semantically correct. I couldn't just generate free-form text and hope it matched, or rely on expensive LLM APIs that might hallucinate.

My solution: **correctness-by-construction**. Instead of generating text and validating afterward, I built 21 parameterized templates that generate both the natural language and Omnilow query atomically from the same parameters. This makes semantic mismatches structurally impossible.

```mermaid
graph LR
    A[Random Parameters] --> B[Template Function]
    B --> C[Natural Language]
    B --> D[Omnilow Query]
    C -.same source.-> D
    style B fill:#e1f5ff
    style C fill:#d4edda
    style D fill:#d4edda
```

## What It Does

**Features I implemented:**
- 21 parameterized templates covering filter, map, reduce, sort, and comparison operations
- 100% validation guarantee (every Omnilow expression is syntax-checked before export)
- Deterministic generation with seed control (same seed = identical output, bit-for-bit)
- Multiple export formats (JSON, JSONL, Parquet)
- Automatic train/validation/test splits (80/10/10)
- Complexity classification (simple/medium/complex based on AST depth)
- Finance domain focus (P/E ratio, ROIC, market cap, intrinsic value, etc.)

## Quick Start

**Installation:**

```bash
pip install -r requirements.txt
```

**Try the interactive demo (recommended for first time):**

```bash
streamlit run demo_ui.py
```

This opens a web interface where you can:
- Pick templates and see example outputs in real-time
- Generate batches with different complexity levels
- Visualize complexity distributions
- Validate custom Omnilow queries

**Or generate datasets from command line:**

```bash
# Generate 1000 examples (takes ~0.5 seconds)
python omnilow_generator.py --n 1000 --output data/my_dataset.jsonl

# Generate with train/val/test splits
python omnilow_generator.py --n 10000 --split --output-dir data --format jsonl

# Generate with statistics report
python omnilow_generator.py --n 1000 --stats-out data/stats.json
```

**Analyze your dataset:**

```bash
# Print stats to console
python analysis.py --input data/omnilow.jsonl

# Export detailed statistics as JSON
python analysis.py --input data/omnilow.jsonl --output data/analysis.json
```

**Run the test suite:**

```bash
python -m unittest discover tests/ -v
```

## Example Output

Here's what the generated data looks like:

```json
{
  "nl": "Filter healthcare stocks with P/E ratio less than 12.81.",
  "omnilow": "FILTER(FILTER(STOCKS, sector == \"Healthcare\"), pe_ratio < 12.81)"
}
```

Notice how the natural language and Omnilow query are perfectly aligned. No hallucinations, no semantic mismatches.

## Interactive Demo

I built a Streamlit web interface for live demonstration and exploration:

```bash
streamlit run demo_ui.py
```

**What you can do:**

1. **Template Explorer**: Browse all 21 templates and see example outputs
2. **Live Generation**: Generate examples with custom settings (n, seed, complexity)
3. **Validation Tester**: Paste Omnilow queries to test the validator
4. **Distribution Viewer**: See complexity distribution charts in real-time

**Why I built this:**

The CLI is great for batch generation, but for understanding how the system works, seeing templates in action, and demonstrating to stakeholders, an interactive UI is invaluable. The demo shows the correctness-by-construction approach visually: pick a template, see both NL and Omnilow generated from the same parameters.

**Demo flow diagram:**

```mermaid
graph LR
    A[User Picks Template] --> B[Template Executes]
    B --> C[NL Generated]
    B --> D[Omnilow Generated]
    C --> E[Display Both]
    D --> E
    E --> F[User Sees Alignment]
    
    style B fill:#cfe2ff
    style E fill:#d4edda
```

The demo UI is completely optional - the core functionality works perfectly from CLI. But for presentations and exploration, it's a powerful tool.

## How It Works

The system is built in layers, with clear separation of concerns:

```mermaid
graph TD
    UI[Demo UI: demo_ui.py] --> B[Core: generator.py]
    A[CLI: omnilow_generator.py] --> B
    B --> C[Templates: templates.py]
    B --> D[Validator: validator.py]
    D --> E[Grammar: grammar.lark]
    C --> F[Random Parameters]
    C --> G[NL + Omnilow Pairs]
    B --> H[Export: export.py]
    H --> I[JSON/JSONL/Parquet]
    
    style UI fill:#d1ecf1
    style A fill:#fff3cd
    style B fill:#cfe2ff
    style C fill:#d1ecf1
    style D fill:#d1ecf1
    style H fill:#d1ecf1
```

The demo UI and CLI are just different interfaces to the same core engine. You can use either depending on your needs (exploration vs. batch generation).

**Architecture breakdown:**

```
omnilow_generator.py         # CLI entrypoint with error handling
analysis.py                   # Dataset analysis and statistics
demo_ui.py                    # Streamlit web interface (interactive demo)
interactive_demo.py           # Terminal-based interactive demo
omnilow/
  ├── grammar.lark            # Minimal Omnilow grammar (EBNF)
  ├── grammar.py              # Parser loader
  ├── validator.py            # Syntax validation with input checks
  ├── templates.py            # 21 parameterized template functions
  ├── generator.py            # Core orchestration logic
  ├── export.py               # Multi-format export + train/val/test splits
  └── stats.py                # Complexity metrics and token analysis
tests/
  ├── test_generator.py       # 13 tests for generation logic
  └── test_parser.py          # 6 tests for parsing and validation
notebooks/
  └── analysis.ipynb          # Interactive Jupyter analysis
```

## The Template Approach

Each template is a function that takes random parameters and generates both NL and Omnilow from the same source. Here's how it works:

```mermaid
sequenceDiagram
    participant Gen as Generator
    participant T as Template
    participant V as Validator
    participant Out as Output
    
    Gen->>T: Call with RNG
    T->>T: Pick random sector="Tech"
    T->>T: Generate NL="Filter tech stocks"
    T->>T: Generate Omnilow='FILTER(STOCKS, sector=="Tech")'
    T->>Gen: Return (NL, Omnilow)
    Gen->>V: Validate Omnilow
    V->>Gen: Valid ✓
    Gen->>Out: Export pair
```

This approach guarantees semantic correctness because both outputs come from the same random choices. They can't diverge.

## Supported Operations

I implemented a minimal but complete subset of Omnilow:

**FILTER**: Filter collections by predicates
```
FILTER(STOCKS, pe_ratio < 15)
FILTER(STOCKS, sector == "Technology")
```

**MAP**: Extract or transform attributes
```
MAP(STOCKS, market_cap)
MAP(FILTER(STOCKS, ...), roic)
```

**REDUCE**: Aggregate operations
```
REDUCE(STOCKS, AVG(pe_ratio))
REDUCE(FILTER(STOCKS, ...), MAX(intrinsic_value))
REDUCE(SORT(STOCKS, ...), TOPK(5))
```

**SORT**: Order by attribute
```
SORT(STOCKS, pe_ratio, ASC)
SORT(STOCKS, market_cap, DESC)
```

**COMPARE**: Compare two values
```
COMPARE(AVG(pe_ratio), 15, ">")
```

The full grammar is defined in [omnilow/grammar.lark](omnilow/grammar.lark) using EBNF notation.

## Complexity Classification

I classify queries by their abstract syntax tree depth:

```mermaid
graph TD
    A[Simple: Depth ≤ 1] --> A1[FILTER STOCKS, pe_ratio < 15]
    B[Medium: Depth = 2] --> B1[MAP FILTER STOCKS, sector == Tech, roic]
    C[Complex: Depth ≥ 3] --> C1[REDUCE MAP FILTER STOCKS, ..., ..., AVG roic]
    
    style A fill:#d4edda
    style B fill:#fff3cd
    style C fill:#f8d7da
```

**Simple queries** (depth 1): Single operation, no nesting
```
FILTER(STOCKS, pe_ratio < 15)
```

**Medium queries** (depth 2): Two operations composed
```
MAP(FILTER(STOCKS, sector == "Tech"), roic)
```

**Complex queries** (depth 3+): Three or more operations chained
```
REDUCE(MAP(FILTER(STOCKS, revenue_growth > 10%), intrinsic_value), AVG(intrinsic_value))
```

The generator can target specific complexity levels or balance them evenly.

## Real Dataset Statistics

Here's what I get from generating 10,000 examples:

```json
{
  "total_examples": 10000,
  "parseable_examples": 10000,
  "parse_errors": 0,
  "complexity_distribution": {
    "simple": 4200,
    "medium": 3333,
    "complex": 2467
  },
  "nl_tokens": {"min": 5, "max": 14, "mean": 8.294},
  "omnilow_tokens": {"min": 6, "max": 38, "mean": 15.708},
  "op_count": {"min": 1, "max": 5, "mean": 1.988},
  "max_depth": {"min": 1, "max": 3, "mean": 1.827}
}
```

Zero parse errors. 100% valid. That's the power of correctness-by-construction.

## Reproducibility

I implemented deterministic generation using seeded random number generators:

```bash
# Generate twice with same seed
python omnilow_generator.py --n 100 --seed 42 --output v1.jsonl
python omnilow_generator.py --n 100 --seed 42 --output v2.jsonl

# Verify they're identical
Get-FileHash v1.jsonl  # SHA256: abc123...
Get-FileHash v2.jsonl  # SHA256: abc123... (same!)
```

This is critical for ML reproducibility and debugging.

## When Official Omnilow Arrives

I designed the system for easy grammar swapping:

**What needs to change:**
1. Replace `omnilow/grammar.lark` with the official grammar
2. Adjust templates in `omnilow/templates.py` to match new syntax

**What stays the same:**
- Validation logic (uses grammar.lark automatically)
- Export pipeline (format-agnostic)
- CLI interface (no breaking changes needed)
- Test framework (logic stays valid)

The architecture isolates grammar assumptions to make updates painless.

## Design Principles

I built this with production systems in mind:

**Correctness first**: Every output is validated before export. No invalid data.

**Reproducibility**: Deterministic generation with seed control. Same seed = identical output.

**Clarity**: Clean, documented code. No magic numbers. Named constants with explanations.

**Testability**: 19 comprehensive tests proving core claims (determinism, validation, complexity).

**Separation of concerns**: Grammar, templates, validation, export are all independent modules.

**Professional UX**: Clear error messages, no stack traces, helpful suggestions.

## Testing

I wrote 19 tests that prove the system works:

**Generator tests** (test_generator.py):
- Seed determinism (same seed = same output)
- Validation correctness (100% of generated examples parse)
- Complexity distribution (balanced mode produces 1/3 each)
- Error handling (invalid inputs raise clear errors)
- Metadata inclusion (template names and complexity tags)

**Parser tests** (test_parser.py):
- Invalid syntax rejection (malformed queries fail validation)
- Template structure (all 21 templates generate valid strings)
- Nested operations (deeply nested queries parse correctly)
- Logical operators (AND/OR composition works)

Run them yourself:

```bash
python -m unittest discover tests/ -v
```

All 19 tests pass in ~0.15 seconds.

## Requirements

**Core dependencies:**
- Python 3.8+
- lark (parser generator for EBNF grammars)

**Optional:**
- pyarrow (for Parquet export format)
- streamlit (for demo UI)

Install everything:
```bash
pip install -r requirements.txt
```


## What I Learned

Building this taught me that **good architecture makes correctness easy**. By choosing templates over free-form generation, I eliminated an entire class of bugs. The result is a system that:

- Generates 10,000 validated examples in ~5 seconds
- Has zero semantic mismatches (guaranteed by construction)
- Is fully reproducible (deterministic with seed control)
- Has production-ready error handling (no stack traces for users)
- Is easy to extend (add templates without touching core logic)

More importantly, I learned that engineering isn't just about writing code that works. It's about writing code that's **obviously correct**, **easy to maintain**, and **honest about its capabilities**.

## Author

Built to demonstration of LLM engineering capabilities for the Omnilow AI Ventures LLM Engineer role.

The code represents my approach to production systems: correctness by construction, comprehensive testing, clear documentation, and thoughtful architecture decisions.
