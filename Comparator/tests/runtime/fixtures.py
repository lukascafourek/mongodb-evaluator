"""Shared fixtures for runtime tests."""
from contextlib import contextmanager
from pathlib import Path
from Comparator.runtime.mongodb import SeededInstance

CASES = Path(__file__).resolve().parents[2] / "BasicTests/cases"
TC01 = CASES / "TC01_F1_correct_exact_reference_shape"

@contextmanager
def fake_instance(image, seed):
    """Provide a stand-in database handle for the runtime lifecycle check."""
    yield SeededInstance("container", object(), "resolved-image")
