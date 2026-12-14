"""Shared fixtures for evaluation tests."""
import json
from Comparator.parsing.results import parse_result

def rows(documents):
    """Parse a list of documents into typed rows."""
    return parse_result(json.dumps(documents), shape="rows").occurrences
