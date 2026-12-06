"""Coordinate evaluation independently of case storage and MongoDB execution."""
from typing import Protocol
from Comparator.evaluation.comparison.fields import compare_keyed_rows, compare_single_document
from Comparator.evaluation.comparison.rows import check_count_order, compare, compare_group_values, compare_group_membership, compare_scalar_result, compare_visible_rows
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
    inspect_pair = getattr(dialect, "inspect_pair", None)
    if inspect_pair is None:
        reference = dialect.inspect_query(case.reference.source, case.reference.label)
        student = dialect.inspect_query(case.student.source, case.student.label)
    else:
        reference, student = inspect_pair(case.reference, case.student)
    ref_rows, stud_rows = provider.results(case, reference, student)
    try:
        return grade_results(case.task_id, case.case_id, config, reference, student, ref_rows, stud_rows)
    except ConfigurationError as exc:
        return configuration_grade(case.task_id, case.case_id, exc)

def computed_field_index(rules):
    """Index the computed field rules by reference field name and check for ambiguity."""
    indexed = {rule["referenceField"]: rule for rule in rules}
    if len(indexed) != len(rules):
        raise UnsupportedCase("Computed field names must be unambiguous")
    return indexed

def grade_results(task_id, case_id, config, reference, student, ref_rows, stud_rows):
    """Grade the student results against the reference results and return a fixture grade."""
    if reference.collection != student.collection:
        raise UnsupportedCase("Queries read different collections")
    if reference.windows:
        raise UnsupportedCase("Query windows require additional evaluation")
    grouped_arrays = any(rule.get("role") in {"array", "pushArray"} for rule in config["computedFields"])
    count_order = config["order"]["mode"] == "byFields"
    if grouped_arrays or count_order:
        if (student.windows or config["projection"]["mode"] != "exactReferenceShape" or config["projection"]["paths"]
                or any(config["numeric"]["double"].values()) or not reference.command_presence("$group")
                or not student.command_presence("$group") or ref_rows.shape != "rows" or stud_rows.shape != "rows"):
            raise UnsupportedCase("Computed group comparison needs unwindowed grouped document results")
        rules = computed_field_index(config["computedFields"])
        if count_order:
            check_count_order(ref_rows.occurrences, config["order"])
            check_count_order(stud_rows.occurrences, config["order"])
        findings = compare_group_values(ref_rows.occurrences, stud_rows.occurrences, rules, config["arrays"])
    elif ref_rows.shape == "scalar" or stud_rows.shape == "scalar":
        findings = compare_scalar_result(ref_rows, stud_rows, config["scalar"])
        if student.windows and not any(issue.code == "RESULT_SHAPE_MISMATCH" for issue in findings):
            raise UnsupportedCase("Query windows require additional evaluation")
    elif (config["computedFields"] and config["projection"]["mode"] == "ignore" and not config["projection"]["paths"]
          and not student.windows and reference.command_presence("$group") and student.command_presence("$group")):
        computed_names = {rule["referenceField"] for rule in config["computedFields"]}
        findings = compare_group_membership(ref_rows.occurrences, stud_rows.occurrences, computed_names)
    else:
        findings = document_findings(config, student, ref_rows, stud_rows)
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
    return fixture_grade(task_id, case_id, findings, config["scoring"],
                         regular_fields=config["regularFields"], field_defaults=config["fieldDefaults"])

def document_findings(config, student, ref_rows, stud_rows):
    """Compare the reference and student results as documents and return a list of findings."""
    if not ref_rows.occurrences:
        raise UnsupportedCase("Empty reference results require separate evidence checks")
    computed = computed_field_index(config["computedFields"])
    double = config["numeric"]["double"]
    numeric_policy = bool(computed or any(double.values()))
    if computed and any(double.values()):
        raise UnsupportedCase("Combined Double and computed-field tolerances require separate evaluation")
    if numeric_policy and config["projection"]["mode"] == "ignore":
        raise UnsupportedCase("Numeric policies require matched rows with visible identifiers")
    if (ref_rows.shape == "document" and config["projection"]["mode"] == "exactReferenceShape"
            and not config["projection"]["paths"] and not numeric_policy):
        if student.windows and not getattr(student, "final_single_limit", False):
            raise UnsupportedCase("Single-document comparison requires an unwindowed result or a final limit of one")
        if len(stud_rows.occurrences) != 1:
            raise UnsupportedCase("Single-document comparison requires exactly one student document")
        return compare_single_document(ref_rows.occurrences[0], stud_rows.occurrences[0], config["arrays"])
    if numeric_policy or config["projection"]["paths"]:
        if student.windows:
            raise UnsupportedCase("Query windows require additional evaluation")
        findings = compare_keyed_rows(ref_rows.occurrences, stud_rows.occurrences,
                                      config["arrays"], config["projection"], computed, double)
    elif config["projection"]["mode"] == "ignore":
        findings = compare_visible_rows(ref_rows.occurrences, stud_rows.occurrences, config["arrays"])
        # A student window cannot explain rows outside the unwindowed reference set.
        if student.windows and not any(issue.code == "WRONG_DOCUMENT_SET" for issue in findings):
            raise UnsupportedCase("Query windows require additional evaluation")
    else:
        if student.windows:
            raise UnsupportedCase("Query windows require additional evaluation")
        findings = compare(ref_rows.occurrences, stud_rows.occurrences, config["arrays"])
    return findings
