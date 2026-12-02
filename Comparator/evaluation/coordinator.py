"""Coordinate evaluation independently of case storage and MongoDB execution."""
from typing import Protocol
from Comparator.evaluation.comparison.rows import compare
from Comparator.evaluation.contracts.configuration import ConfigurationError, repository_preset, resolve
from Comparator.evaluation.contracts.output import configuration_grade
from Comparator.evaluation.grading import fixture_grade
from Comparator.evaluation.model import EvaluationCase, Finding, QueryFacts, UnsupportedCase
from Comparator.values import ParsedResult

class ResultProvider(Protocol):
    """A provider of reference and student results for one evaluation case."""

    def results(self, case: EvaluationCase, reference: QueryFacts,
                student: QueryFacts) -> tuple[ParsedResult, ParsedResult]:
        """Return the reference and student results for the given case and query facts."""
        ...

def evaluate(case: EvaluationCase, provider: ResultProvider, dialect):
    """Resolve the configuration and evaluate the case using the given result provider and dialect."""
    try:
        config = prepare_config(case, dialect)
    except ConfigurationError as exc:
        return configuration_grade(case.task_id, case.case_id, exc)
    return evaluate_resolved(case, provider, dialect, config)

def prepare_config(case, dialect):
    """Validate and resolve the configuration for the given case and dialect."""
    config = resolve(case.task_id, case.configuration).settings
    check_support(config, dialect.SUPPORTED_COMMANDS)
    return config

def evaluate_resolved(case, provider, dialect, config):
    """Evaluate the case using the given result provider, dialect, and resolved configuration."""
    inspect_pair = getattr(dialect, "inspect_pair", None)
    if inspect_pair is None:
        reference = dialect.inspect_query(case.reference.source, case.reference.label)
        student = dialect.inspect_query(case.student.source, case.student.label)
    else:
        reference, student = inspect_pair(case.reference, case.student)
    ref_rows, stud_rows = provider.results(case, reference, student)
    return grade_rows(case.task_id, case.case_id, config, reference, student, ref_rows, stud_rows)

def check_support(config, supported_commands):
    """Raise UnsupportedCase if the configuration is not supported by this evaluation implementation."""
    baseline = repository_preset("REFERENCE_COMPATIBLE")
    for key, value in baseline.items():
        if key in {"presetId", "description", "arrays", "scoring", "policy"}:
            continue
        if config[key] != value:
            raise UnsupportedCase(f"Unsupported settings for {key}")
    policy = config["policy"]
    if policy["commandDetection"] != "structural" or policy["requireEffectiveCommands"]:
        raise UnsupportedCase("Only structural command policies are supported")
    requested = set(policy["requiredCommands"]) | set(policy["forbiddenCommands"])
    if requested - supported_commands:
        raise UnsupportedCase(f"Unsupported command policy: {sorted(requested - supported_commands)}")
    arrays = config["arrays"]
    for path, rule in arrays["paths"].items():
        if rule.keys() - {"order", "completeness", "extraWeight"}:
            raise UnsupportedCase(f"Unsupported array settings for {path}")
    if config["scoring"]["weights"].keys() - {"MISSING_FIELD", "EXTRA_FIELD", "EXTRA_ARRAY_ITEM"}:
        raise UnsupportedCase("Unsupported issue weight override")

def grade_rows(task_id, case_id, config, reference, student, ref_rows, stud_rows):
    """Grade the student results against the reference results and return a fixture grade."""
    if reference.collection != student.collection:
        raise UnsupportedCase("Queries read different collections")
    if reference.windows or student.windows:
        raise UnsupportedCase("Query windows require additional evaluation")
    if not ref_rows.occurrences:
        raise UnsupportedCase("Empty reference results require separate evidence checks")
    findings = compare(ref_rows.occurrences, stud_rows.occurrences, config["arrays"])
    policy = config["policy"]
    rules = ((policy["requiredCommands"], True, "REQUIRED_COMMAND_MISSING"),
             (policy["forbiddenCommands"], False, "FORBIDDEN_COMMAND_USED"))
    for commands, expected, issue in rules:
        for command in commands:
            present = student.command_presence(command)
            if present is None:
                raise UnsupportedCase(f"Cannot establish structural presence of {command}")
            if present != expected:
                findings.append(Finding(issue, command=command))
    return fixture_grade(task_id, case_id, findings, config["scoring"])
