"""Thesis appendix examples adapter."""
from pathlib import Path
from Comparator.evaluation.adapters.basic_tests import (
    LIVE_SOURCE, SUPPORTED_COMMANDS, inspect_pair, inspect_query, load_case, window_facts,
)
from Comparator.evaluation.adapters import basic_tests
from Comparator.runtime.live import live_pair, live_providers

ROOT = Path(__file__).resolve().parent

def case_directories():
    """Return the list of directories containing the appendix examples."""
    return sorted(ROOT.glob("[0-9][0-9]_*"))

def books_pair():
    """Start a live pair of providers for the books dataset."""
    return live_pair(ROOT / "books.mongodb.js", {"books": 4})

def session(*, live, shared, batch):
    """Reuse the basic_tests.session function to run the appendix examples."""
    if live:
        return live_providers(shared, batch, pair_factory=books_pair)
    return basic_tests.session(live=False, shared=shared, batch=batch)
