"""Derive the set of supported test cases from the prototype selection CSV file."""
import csv
from pathlib import Path

BASIC = Path(__file__).resolve().parents[2] / "BasicTests"

def load_selection(path):
    """Reject duplicate IDs and unknown modes before building either batch."""
    modes = {}
    with path.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            name, mode = row["case_id"], row["acceptance_mode"]
            if not name or not name.isidentifier() or name in modes:
                raise ValueError(f"Invalid or duplicate case ID: {name}")
            if mode not in {"shared_dataset", "invalid_output_contract"}:
                raise ValueError(f"Unknown acceptance mode for {name}: {mode}")
            modes[name] = mode
    if not modes:
        raise ValueError("Empty prototype selection")
    return modes

_modes = load_selection(BASIC / "prototype_selection.csv")
SUPPORTED_CASES = tuple(sorted(_modes))
STORED_ONLY = frozenset(name for name, mode in _modes.items() if mode == "invalid_output_contract")
LIVE_CASES = tuple(name for name in SUPPORTED_CASES if name not in STORED_ONLY)
