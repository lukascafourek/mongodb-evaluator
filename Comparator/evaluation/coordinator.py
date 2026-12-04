"""Coordinate evaluation independently of case storage and MongoDB execution."""
from dataclasses import replace
from typing import Protocol
from Comparator.evaluation.comparison.fields import compare_keyed_rows
from Comparator.evaluation.comparison.rows import compare, compare_visible_rows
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
        if key == "input" and config[key]["format"] in {"json", "extendedJson"}:
            value = {**value, "format": config[key]["format"]}
        if key == "projection":
            projection = config[key]
            if projection["mode"] in {"ignore", "exactReferenceShape"} and all(
                    rule.keys() <= {"mode", "requiredFields"} and
                    rule.get("mode") in {"ignore", "exactReferenceShape"} and
                    all(name.isidentifier() for name in rule.get("requiredFields", ()))
                    for rule in projection["paths"].values()):
                value = {**value, "mode": projection["mode"], "paths": projection["paths"]}
        if key == "regularFields" and all(rule.keys() <= {"missingWeight"} for rule in config[key].values()):
            value = config[key]
        if key == "fieldDefaults":
            regular = {**value["regularField"], "missingWeight": config[key]["regularField"]["missingWeight"]}
            value = {**value, "regularField": regular}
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
    if not ref_rows.occurrences:
        raise UnsupportedCase("Empty reference results require separate evidence checks")
    if reference.windows:
        raise UnsupportedCase("Query windows require additional evaluation")
    if config["projection"]["paths"]:
        if student.windows:
            raise UnsupportedCase("Query windows require additional evaluation")
        findings = compare_keyed_rows(ref_rows.occurrences, stud_rows.occurrences,
                                      config["arrays"], config["projection"])
    elif config["projection"]["mode"] == "ignore":
        findings = compare_visible_rows(ref_rows.occurrences, stud_rows.occurrences)
        # A student window cannot explain rows outside the unwindowed reference set.
        if student.windows and not any(issue.code == "WRONG_DOCUMENT_SET" for issue in findings):
            raise UnsupportedCase("Query windows require additional evaluation")
    else:
        if student.windows:
            raise UnsupportedCase("Query windows require additional evaluation")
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
    default = config["fieldDefaults"]["regularField"]["missingWeight"]
    missing_weight = config["scoring"]["weights"].get("MISSING_FIELD", default)
    for index, finding in enumerate(findings):
        if finding.code == "MISSING_FIELD":
            local = config["regularFields"].get(finding.field, {})
            findings[index] = replace(finding, weight_override=local.get("missingWeight", missing_weight))
    return fixture_grade(task_id, case_id, findings, config["scoring"])
