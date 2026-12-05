"""Read BasicTests identifiers and stored result evidence."""
from contextlib import contextmanager, nullcontext
from dataclasses import dataclass
from pathlib import Path
from Comparator.evaluation.contracts.configuration import ConfigurationError, read_json
from Comparator.evaluation.model import EvaluationCase, QuerySource, UnsupportedCase
from Comparator.evaluation.adapters.supported import SUPPORTED_CASES
from Comparator.parsing.results import parse_result
from Comparator.parsing.queries import NESTED_OPERATORS, analyze_queries, analyze_query
from Comparator.parsing.read_commands import READ_METHODS, READ_STAGES, supported_pipeline
from Comparator.runtime.live import live_providers

LIVE_SOURCE = "mongodb"
SUPPORTED_COMMANDS = {"sort"} | READ_METHODS | READ_STAGES | NESTED_OPERATORS

def inspect_query(source, query_file):
    """Return the analysis of a fully inspected, supported read query."""
    return _supported(analyze_query(source), query_file)

def inspect_pair(reference, student):
    """Inspect the two sources together and preserve role-specific diagnostics."""
    ref, stud = analyze_queries((reference.source, student.source))
    return _supported(ref, reference.label), _supported(stud, student.label)

def _supported(query, query_file):
    """Require that the query is fully analyzed and supported by the built-in backend."""
    if query.parse_status != "parsed" or not query.structural_complete:
        raise UnsupportedCase(f"{query_file}: incomplete query analysis ({query.parse_status}, {query.limitations})")
    if query.api not in READ_METHODS:
        raise UnsupportedCase(f"{query_file}: unsupported read query {query.api}")
    if query.api == "aggregate" and not supported_pipeline(query):
        raise UnsupportedCase(f"{query_file}: unsupported pipeline stage or arguments")
    return query

def identifiers(folder):
    """Read the task and case IDs and verify the case directory name."""
    metadata = read_json(folder / "query_provenance.json")
    if metadata["caseId"] != folder.name:
        raise ValueError("Directory and provenance caseId differ")
    return metadata["taskId"], folder.name

def _stored_result(path, result_format, query):
    """Parse a saved BasicTests result with the fixture JSON profile."""
    shape = {"findOne": "document", "countDocuments": "scalar"}.get(query.api, "rows")
    return parse_result(path.read_text(encoding="utf-8"), shape=shape, format=result_format)

def load_case(folder: Path) -> EvaluationCase:
    """Load the BasicTests case configuration and query sources from a folder."""
    task_id, case_id = identifiers(folder)

    def source(filename):
        """Keep the fixture filename for parser diagnostics."""
        return QuerySource((folder / filename).read_text(encoding="utf-8"), filename)

    try:
        config = read_json(folder / "comparison.json")
    except ValueError as exc:
        # The case identity is already known; malformed configuration JSON is a grading error.
        raise ConfigurationError(str(exc), task_id=task_id, case_id=case_id) from exc
    return EvaluationCase(task_id, case_id, config, source("ref_query.mongodb.js"), source("student_query.mongodb.js"))

@dataclass(frozen=True)
class StoredResults:
    """Provide access to the stored results of a BasicTests case."""
    folder: Path

    def results(self, case, reference, student):
        """Read both saved results in reference and student order."""
        result_format = "ejson" if case.configuration.get("input", {}).get("format") == "extendedJson" else "json"
        return (_stored_result(self.folder / "ref_result.out", result_format, reference),
                _stored_result(self.folder / "stud_result.out", result_format, student))

def case_directories():
    """List the BasicTests directories supported by the built-in backend."""
    root = Path(__file__).resolve().parents[2] / "BasicTests/cases"
    return [root / name for name in SUPPORTED_CASES]

@contextmanager
def session(*, live, shared, batch):
    """Yield a per-case provider factory and release batch resources on exit."""
    if not live:
        yield lambda folder, record: nullcontext(StoredResults(folder))
        return
    with live_providers(shared, batch) as providers:
        yield providers
