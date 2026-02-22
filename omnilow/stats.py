import re
from collections import Counter

from lark import Tree, UnexpectedInput

from .grammar import get_parser

OP_NODES = {"filter_expr", "map_expr", "reduce_expr", "sort_expr", "compare_expr"}


def tokenize_nl(text):
    """Tokenize natural language text into word tokens.
    
    Extracts alphanumeric words and preserves apostrophes (e.g., "stock's").
    Ignores punctuation and whitespace.
    
    Args:
        text: Natural language string to tokenize
        
    Returns:
        List of token strings
        
    Example:
        >>> tokenize_nl("Filter stocks with P/E ratio less than 15.")
        ['Filter', 'stocks', 'with', 'P', 'E', 'ratio', 'less', 'than', '15']
    """
    return re.findall(r"[A-Za-z0-9_']+", text)


def tokenize_omnilow(text):
    """Tokenize Omnilow expression into discrete tokens.
    
    Handles: identifiers, numbers (int/float/percent), operators, punctuation, strings.
    
    Note: String literals do not support escaped quotes. If your Omnilow
    contains nested quotes like "tech \\"quoted\\" sector", tokenization may be incorrect.
    This is acceptable for the current minimal Omnilow subset.
    
    Args:
        text: Omnilow expression string to tokenize
        
    Returns:
        List of token strings
        
    Example:
        >>> tokenize_omnilow('FILTER(STOCKS, pe_ratio < 12)')
        ['FILTER', '(', 'STOCKS', ',', 'pe_ratio', '<', '12', ')']
    """
    pattern = r'[A-Za-z_][A-Za-z0-9_]*|\d+\.\d+%?|\d+%?|==|!=|<=|>=|[()\[\],]|\+|-|\*|/|<|>|=|"[^"]*"'
    return re.findall(pattern, text)


def complexity_from_tree(tree):
    op_count = 0
    max_depth = 0

    def visit(node, depth):
        nonlocal op_count, max_depth
        if isinstance(node, Tree):
            if node.data in OP_NODES:
                op_count += 1
                depth += 1
                if depth > max_depth:
                    max_depth = depth
            for child in node.children:
                visit(child, depth)

    visit(tree, 0)
    if max_depth <= 1:
        bucket = "simple"
    elif max_depth == 2:
        bucket = "medium"
    else:
        bucket = "complex"
    return {"op_count": op_count, "max_depth": max_depth, "bucket": bucket}


def _summarize(values):
    if not values:
        return {"min": 0, "max": 0, "mean": 0}
    return {
        "min": min(values),
        "max": max(values),
        "mean": round(sum(values) / len(values), 3),
    }


def compute_stats(examples):
    parser = get_parser()
    nl_tokens = []
    om_tokens = []
    parse_errors = 0
    complexity_counter = Counter()
    op_counts = []
    max_depths = []

    for item in examples:
        nl = item.get("nl", "")
        om = item.get("omnilow", "")
        nl_tokens.append(len(tokenize_nl(nl)))
        om_tokens.append(len(tokenize_omnilow(om)))

        try:
            tree = parser.parse(om)
        except UnexpectedInput:
            parse_errors += 1
            continue

        complexity = complexity_from_tree(tree)
        complexity_counter[complexity["bucket"]] += 1
        op_counts.append(complexity["op_count"])
        max_depths.append(complexity["max_depth"])

    total = len(examples)
    return {
        "total_examples": total,
        "parseable_examples": total - parse_errors,
        "parse_errors": parse_errors,
        "nl_tokens": _summarize(nl_tokens),
        "omnilow_tokens": _summarize(om_tokens),
        "complexity_distribution": dict(complexity_counter),
        "op_count": _summarize(op_counts),
        "max_depth": _summarize(max_depths),
    }
