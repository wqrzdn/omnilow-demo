from functools import lru_cache
from pathlib import Path

from lark import Lark


@lru_cache(maxsize=1)
def get_parser():
    grammar_path = Path(__file__).with_name("grammar.lark")
    return Lark.open(str(grammar_path), parser="lalr", start="start")
