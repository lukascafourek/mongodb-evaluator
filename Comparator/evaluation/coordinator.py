"""Coordinate evaluation independently of case storage and MongoDB execution."""
from typing import Protocol
from Comparator.evaluation.comparison.windows import compare_window
from Comparator.evaluation.comparison.dispatch import compare_results
from Comparator.evaluation.contracts.configuration import ConfigurationError, resolve
from Comparator.evaluation.contracts.output import configuration_grade
from Comparator.evaluation.grading import fixture_grade
from Comparator.evaluation.model import EvaluationCase, Finding, QueryFacts, UnsupportedCase
from Comparator.evaluation.support import check_support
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
    invalid_output = getattr(provider, "invalid_student_output", None)
    if invalid_output is not None and invalid_output(case):
        return fixture_grade(case.task_id, case.case_id, [Finding("INVALID_OUTPUT")], config)
    inspect_pair = getattr(dialect, "inspect_pair", None)
    if inspect_pair is None:
        reference = dialect.inspect_query(case.reference.source, case.reference.label)
        student = dialect.inspect_query(case.student.source, case.student.label)
    else:
        reference, student = inspect_pair(case.reference, case.student)
    ref_rows, stud_rows = provider.results(case, reference, student)
    try:
        if config["window"]["mode"] == "required":
            inspect_window = getattr(dialect, "window_facts", None)
            if inspect_window is None:
                raise UnsupportedCase("Backend cannot inspect terminal windows")
            ref_window = inspect_window(case.reference.source, reference)
            stud_window = inspect_window(case.student.source, student)
            full = None
            if config["window"]["referenceResultIsWindowed"]:
                obtain = getattr(provider, "full_reference", None)
                if obtain is None:
                    raise UnsupportedCase("Provider cannot supply a full reference result")
                full = obtain(case, reference)
            findings = compare_window(config, ref_window, stud_window, ref_rows, stud_rows, full)
        else:
            findings = compare_results(config, reference, student, ref_rows, stud_rows)
        return grade_findings(case.task_id, case.case_id, config, student, findings)
    except ConfigurationError as exc:
        return configuration_grade(case.task_id, case.case_id, exc)

def grade_findings(task_id, case_id, config, student, findings):
    """Apply policy rules to the findings and return a final grade."""
    policy = config["policy"]
    rules = ((policy["requiredCommands"], True, "REQUIRED_COMMAND_MISSING"),
             (policy["forbiddenCommands"], False, "FORBIDDEN_COMMAND_USED"))
    for commands, expected, issue in rules:
        for command in commands:
            present = student.command_presence(command)
            if present is None:
                raise UnsupportedCase(f"Cannot establish structural presence of {command}")
            if present != expected:
                # A forbidden result-producing method already explains its incompatible shape.
                if not expected and command == getattr(student, "api", None):
                    findings = [item for item in findings if item.code != "RESULT_SHAPE_MISMATCH"]
                findings.append(Finding(issue, command=command))
    return fixture_grade(task_id, case_id, findings, config)
