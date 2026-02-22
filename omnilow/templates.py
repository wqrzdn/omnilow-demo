from dataclasses import dataclass
from typing import Callable, Tuple
import random


@dataclass(frozen=True)
class Template:
    name: str
    complexity: str
    builder: Callable[[random.Random], Tuple[str, str]]

# Domain constants for finance/equity investing
SECTORS = ["Technology", "Healthcare", "Financials", "Energy", "Industrials", "Consumer_Staples"]
COUNTRIES = ["USA", "Canada", "UK"]
TICKERS = ["AAPL", "MSFT", "GOOG", "AMZN", "NVDA", "BRK_B", "JPM", "JNJ"]

# Metric definitions with realistic value ranges for equity value investing
# Ranges are chosen to represent typical values seen in fundamental analysis
METRICS = [
    {"name": "pe_ratio", "nl": "P/E ratio", "kind": "number", "min": 5, "max": 40},
    {"name": "market_cap", "nl": "market cap", "kind": "number", "min": 5, "max": 500},
    {"name": "revenue_growth", "nl": "revenue growth", "kind": "percent", "min": 2, "max": 30},
    {"name": "debt_to_equity", "nl": "debt-to-equity ratio", "kind": "number", "min": 0.1, "max": 3.0},
    {"name": "free_cash_flow", "nl": "free cash flow", "kind": "number", "min": 1, "max": 120},
    {"name": "roic", "nl": "ROIC", "kind": "percent", "min": 5, "max": 30},
    {"name": "gross_margin", "nl": "gross margin", "kind": "percent", "min": 10, "max": 80},
    {"name": "valuation_gap", "nl": "valuation gap", "kind": "percent", "min": 5, "max": 60},
    {"name": "earnings_growth", "nl": "earnings growth", "kind": "percent", "min": 2, "max": 25},
    {"name": "intrinsic_value", "nl": "intrinsic value", "kind": "number", "min": 10, "max": 500},
]

MAP_METRICS = ["intrinsic_value", "gross_margin", "free_cash_flow", "valuation_gap"]

# TOPK/BOTTOMK choices: Common analyst queries for "top N stocks"
# Values represent typical screening sizes (top 5, 10, or 15 stocks)
REDUCE_K_VALUES = [5, 10, 15]

# Comparison operators used in FILTER conditions
COMPARISON_OPERATORS = [">", "<", ">=", "<="]

# Sort order options
SORT_ORDERS = ["ASC", "DESC"]


def _metric_by_name(name):
    for metric in METRICS:
        if metric["name"] == name:
            return metric
    raise KeyError(name)


def _format_number(value):
    if float(value).is_integer():
        return str(int(value))
    text = f"{value:.2f}"
    return text.rstrip("0").rstrip(".")


def _metric_value(metric, rng):
    if metric["kind"] == "percent":
        val = rng.randint(int(metric["min"]), int(metric["max"]))
        return f"{val}%", f"{val}%"
    val = rng.uniform(metric["min"], metric["max"])
    if rng.random() < 0.5:
        val = round(val)
    value = _format_number(val)
    return value, value


def _cmp_words(op):
    return {
        ">": "greater than",
        "<": "less than",
        ">=": "at least",
        "<=": "at most",
        "==": "equal to",
        "=": "equal to",
        "!=": "not equal to",
    }[op]


def _pick_metric(rng):
    return rng.choice(METRICS)


def _pick_map_metric(rng):
    name = rng.choice(MAP_METRICS)
    return _metric_by_name(name)


def _pick_sector(rng):
    return rng.choice(SECTORS)


def _pick_country(rng):
    return rng.choice(COUNTRIES)


def _pick_tickers(rng):
    a, b = rng.sample(TICKERS, 2)
    return a, b


def _template_filter_metric(rng):
    metric = _pick_metric(rng)
    op = rng.choice(COMPARISON_OPERATORS)
    value_om, value_nl = _metric_value(metric, rng)
    nl = f"Filter stocks with {metric['nl']} {_cmp_words(op)} {value_nl}."
    om = f"FILTER(STOCKS, {metric['name']} {op} {value_om})"
    return nl, om


def _template_filter_sector(rng):
    sector = _pick_sector(rng)
    nl = f"Filter stocks in the {sector.lower()} sector."
    om = f'FILTER(STOCKS, sector == "{sector}")'
    return nl, om


def _template_filter_sector_list(rng):
    sector_a, sector_b = rng.sample(SECTORS, 2)
    nl = f"Filter stocks in {sector_a} or {sector_b}."
    om = f'FILTER(STOCKS, sector IN ["{sector_a}","{sector_b}"])'
    return nl, om


def _template_filter_country(rng):
    country = _pick_country(rng)
    nl = f"Filter stocks based in {country}."
    om = f'FILTER(STOCKS, country == "{country}")'
    return nl, om


def _template_map_metric(rng):
    metric = _pick_map_metric(rng)
    nl = f"Map each stock to {metric['nl']}."
    om = f"MAP(STOCKS, {metric['name']})"
    return nl, om


def _template_reduce_avg(rng):
    metric = _pick_metric(rng)
    nl = f"Compute the average {metric['nl']} across stocks."
    om = f"REDUCE(STOCKS, AVG({metric['name']}))"
    return nl, om


def _template_reduce_sum(rng):
    metric = _metric_by_name("free_cash_flow")
    nl = "Compute total free cash flow across stocks."
    om = f"REDUCE(STOCKS, SUM({metric['name']}))"
    return nl, om


def _template_reduce_count(rng):
    nl = "Count the number of stocks in the universe."
    om = "REDUCE(STOCKS, COUNT())"
    return nl, om


def _template_sort_metric(rng):
    """Generate simple SORT operation on a metric.
    
    Produces queries like:
    NL: "Sort stocks by P/E ratio in ascending order."
    Omnilow: "SORT(STOCKS, pe_ratio, ASC)"
    """
    metric = _pick_metric(rng)
    order = rng.choice(SORT_ORDERS)
    nl = f"Sort stocks by {metric['nl']} in {order.lower()} order."
    om = f"SORT(STOCKS, {metric['name']}, {order})"
    return nl, om


def _template_compare_tickers(rng):
    metric = _metric_by_name("intrinsic_value")
    a, b = _pick_tickers(rng)
    nl = f"Compare intrinsic value of {a} vs {b}."
    om = f"COMPARE({metric['name']}({a}), {metric['name']}({b}), >)"
    return nl, om


def _template_filter_map(rng):
    """Generate FILTER → MAP pipeline.
    
    Produces queries like:
    NL: "For stocks with P/E ratio > 15, map intrinsic value."
    Omnilow: "MAP(FILTER(STOCKS, pe_ratio > 15), intrinsic_value)"
    
    Demonstrates composition of FILTER and MAP operations.
    """
    metric = _pick_metric(rng)
    op = rng.choice([">", "<"])  # Subset of operators for this template
    value_om, value_nl = _metric_value(metric, rng)
    nl = f"For stocks with {metric['nl']} {_cmp_words(op)} {value_nl}, map intrinsic value."
    om = f"MAP(FILTER(STOCKS, {metric['name']} {op} {value_om}), intrinsic_value)"
    return nl, om


def _template_filter_sort(rng):
    sector = _pick_sector(rng)
    nl = f"Sort {sector.lower()} stocks by valuation gap descending."
    om = f'SORT(FILTER(STOCKS, sector == "{sector}"), valuation_gap, DESC)'
    return nl, om


def _template_filter_reduce(rng):
    """Generate FILTER → REDUCE pipeline.
    
    Produces queries like:
    NL: "Average ROIC for stocks with revenue growth greater than 15%."
    Omnilow: "REDUCE(FILTER(STOCKS, revenue_growth > 15%), AVG(roic))"
    
    Filter by one metric, aggregate another - common analytical pattern.
    """
    metric = _metric_by_name("revenue_growth")
    value_om, value_nl = _metric_value(metric, rng)
    nl = f"Average ROIC for stocks with revenue growth greater than {value_nl}."
    om = f"REDUCE(FILTER(STOCKS, {metric['name']} > {value_om}), AVG(roic))"
    return nl, om


def _template_map_reduce(rng):
    metric = _metric_by_name("free_cash_flow")
    nl = "Average free cash flow across mapped stocks."
    om = f"REDUCE(MAP(STOCKS, {metric['name']}), AVG({metric['name']}))"
    return nl, om


def _template_double_filter(rng):
    """Generate nested FILTER → FILTER pipeline.
    
    Produces queries like:
    NL: "Filter technology stocks with P/E ratio less than 15."
    Omnilow: "FILTER(FILTER(STOCKS, sector == \"Technology\"), pe_ratio < 15)"
    
    Demonstrates filter composition (sector + metric conditions).
    """
    sector = _pick_sector(rng)
    metric = _metric_by_name("pe_ratio")
    value_om, value_nl = _metric_value(metric, rng)
    nl = f"Filter {sector.lower()} stocks with P/E ratio less than {value_nl}."
    om = (
        f'FILTER(FILTER(STOCKS, sector == "{sector}"), {metric["name"]} < {value_om})'
    )
    return nl, om


def _template_filter_map_sort(rng):
    """Generate FILTER → MAP → SORT pipeline (complex).
    
    Produces queries like:
    NL: "Sort intrinsic value for stocks with debt-to-equity less than 0.5."
    Omnilow: "SORT(MAP(FILTER(STOCKS, debt_to_equity < 0.5), intrinsic_value), intrinsic_value, DESC)"
    
    Three-stage pipeline: filter by condition, extract metric, sort results.
    """
    metric = _metric_by_name("debt_to_equity")
    value_om, value_nl = _metric_value(metric, rng)
    nl = f"Sort intrinsic value for stocks with debt-to-equity less than {value_nl}."
    om = (
        f"SORT(MAP(FILTER(STOCKS, {metric['name']} < {value_om}), intrinsic_value), intrinsic_value, DESC)"
    )
    return nl, om


def _template_filter_map_reduce(rng):
    """Generate FILTER → MAP → REDUCE pipeline (complex).
    
    Produces queries like:
    NL: "Average intrinsic value for stocks with market cap greater than 100."
    Omnilow: "REDUCE(MAP(FILTER(STOCKS, market_cap > 100), intrinsic_value), AVG(intrinsic_value))"
    
    Three-stage pipeline: filter, extract, aggregate - typical analytical workflow.
    """
    metric = _metric_by_name("market_cap")
    value_om, value_nl = _metric_value(metric, rng)
    nl = f"Average intrinsic value for stocks with market cap greater than {value_nl}."
    om = (
        f"REDUCE(MAP(FILTER(STOCKS, {metric['name']} > {value_om}), intrinsic_value), AVG(intrinsic_value))"
    )
    return nl, om


def _template_sort_topk(rng):
    """Generate SORT → REDUCE(TOPK) pipeline.
    
    Produces queries like:
    NL: "Get top 10 stocks by valuation gap."
    Omnilow: "REDUCE(SORT(STOCKS, valuation_gap, DESC), TOPK(10))"
    
    Demonstrates chaining sort with top-K reduction.
    """
    metric = _metric_by_name("valuation_gap")
    k = rng.choice(REDUCE_K_VALUES)
    nl = f"Get top {k} stocks by valuation gap."
    om = f"REDUCE(SORT(STOCKS, {metric['name']}, DESC), TOPK({k}))"
    return nl, om


def _template_compare_sector_roic(rng):
    """Generate complex COMPARE with aggregated sector metrics.
    
    Produces queries like:
    NL: "Compare average ROIC between Technology and Healthcare sectors."
    Omnilow: "COMPARE(REDUCE(FILTER(STOCKS, sector == \"Technology\"), AVG(roic)), 
                     REDUCE(FILTER(STOCKS, sector == \"Healthcare\"), AVG(roic)), >)"
    
    Demonstrates nested operations: filter by sector, aggregate, then compare results.
    """
    sector_a, sector_b = rng.sample(SECTORS, 2)
    nl = f"Compare average ROIC between {sector_a} and {sector_b} sectors."
    om = (
        f'COMPARE(REDUCE(FILTER(STOCKS, sector == "{sector_a}"), AVG(roic)), '
        f'REDUCE(FILTER(STOCKS, sector == "{sector_b}"), AVG(roic)), >)'
    )
    return nl, om


def _template_compare_growth(rng):
    metric = _metric_by_name("earnings_growth")
    a, b = _pick_tickers(rng)
    nl = f"Compare earnings growth of {a} vs {b}."
    om = f"COMPARE({metric['name']}({a}), {metric['name']}({b}), >)"
    return nl, om


def _template_filter_in_list_then_reduce(rng):
    sector_a, sector_b = rng.sample(SECTORS, 2)
    nl = f"Average ROIC for stocks in {sector_a} or {sector_b}."
    om = (
        f'REDUCE(FILTER(STOCKS, sector IN ["{sector_a}","{sector_b}"]), AVG(roic))'
    )
    return nl, om


def _template_sort_then_map(rng):
    metric = _metric_by_name("valuation_gap")
    nl = "Map intrinsic value after sorting by valuation gap."
    om = f"MAP(SORT(STOCKS, {metric['name']}, DESC), intrinsic_value)"
    return nl, om


def _template_map_then_sort(rng):
    metric = _metric_by_name("free_cash_flow")
    nl = "Sort by free cash flow after mapping it."
    om = f"SORT(MAP(STOCKS, {metric['name']}), {metric['name']}, DESC)"
    return nl, om


def load_templates():
    return [
        Template("filter_metric", "simple", _template_filter_metric),
        Template("filter_sector", "simple", _template_filter_sector),
        Template("filter_sector_list", "simple", _template_filter_sector_list),
        Template("filter_country", "simple", _template_filter_country),
        Template("map_metric", "simple", _template_map_metric),
        Template("reduce_avg", "simple", _template_reduce_avg),
        Template("reduce_sum", "simple", _template_reduce_sum),
        Template("reduce_count", "simple", _template_reduce_count),
        Template("sort_metric", "simple", _template_sort_metric),
        Template("compare_tickers", "simple", _template_compare_tickers),
        Template("filter_map", "medium", _template_filter_map),
        Template("filter_sort", "medium", _template_filter_sort),
        Template("filter_reduce", "medium", _template_filter_reduce),
        Template("map_reduce", "medium", _template_map_reduce),
        Template("double_filter", "medium", _template_double_filter),
        Template("sort_topk", "medium", _template_sort_topk),
        Template("filter_in_list_reduce", "medium", _template_filter_in_list_then_reduce),
        Template("sort_then_map", "medium", _template_sort_then_map),
        Template("map_then_sort", "medium", _template_map_then_sort),
        Template("filter_map_sort", "complex", _template_filter_map_sort),
        Template("filter_map_reduce", "complex", _template_filter_map_reduce),
        Template("compare_sector_roic", "complex", _template_compare_sector_roic),
        Template("compare_growth", "complex", _template_compare_growth),
    ]
