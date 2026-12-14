"""Evidence and findings shared by adapters, comparison and grading."""
from dataclasses import dataclass
from typing import Protocol

@dataclass(frozen=True)
class Finding:
    """A comparison issue with the evidence and optional weight used for grading."""
    code: str
    field: str | None = None
    path: str | None = None
    command: str | None = None
    expected_count: int | None = None
    actual_count: int | None = None
    diagnostic_values: tuple[str | int | float | dict, str | int | float | dict] | None = None
    affected_ids: tuple[str, ...] = ()
    weight_override: float | None = None
    fields: tuple[str, ...] = ()
    expected_limit: int | None = None

class UnsupportedCase(ValueError):
    """This integration cannot establish the requested grade."""

class QueryFacts(Protocol):
    """Facts the shared document rules can check for a backend query."""

    @property
    def collection(self) -> str | None:
        """Return the logical collection read by the query."""
        ...

    @property
    def windows(self) -> tuple:
        """Return explicit result windows, in query order."""
        ...

    def command_presence(self, name: str) -> bool | None:
        """Return presence, absence or unknown for the requested operation."""
        ...

@dataclass(frozen=True)
class QuerySource:
    """Query text and a diagnostic label supplied by the input adapter."""
    source: str
    label: str

@dataclass(frozen=True)
class EvaluationCase:
    """Inputs needed for evaluation before the result source is selected."""
    task_id: str
    case_id: str
    configuration: dict
    reference: QuerySource
    student: QuerySource
