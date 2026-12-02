"""Repository for test fixtures and test cases for the Comparator package."""
from pathlib import Path
from Comparator.evaluation.contracts.configuration import read_json

BASIC = Path(__file__).resolve().parents[2] / "BasicTests"

def case_folders(group):
    """Check the manifest for the given group and return a list of paths to each case folder."""
    catalog = read_json(BASIC / "manifest.json")[group]
    root = BASIC / catalog["path"]
    ids = catalog["case_ids"]
    if (not ids or len(set(ids)) != catalog["count"]
            or sorted(ids) != sorted(p.name for p in root.iterdir() if p.is_dir())):
        raise ValueError(f"Fixture inventory differs from the manifest for {group}")
    return [root / name for name in ids]
