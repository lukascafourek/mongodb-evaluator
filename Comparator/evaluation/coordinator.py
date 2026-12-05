"""Coordinate evaluation independently of case storage and MongoDB execution."""
from typing import Protocol
from Comparator.evaluation.comparison.fields import compare_keyed_rows, compare_single_document
from Comparator.evaluation.comparison.rows import check_count_order, compare, compare_group_values, compare_group_membership, compare_scalar_result, compare_visible_rows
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
    try:
        return grade_rows(case.task_id, case.case_id, config, reference, student, ref_rows, stud_rows)
    except ConfigurationError as exc:
        return configuration_grade(case.task_id, case.case_id, exc)

def check_support(config, supported_commands):
    """Raise UnsupportedCase if the configuration is not supported by this evaluation implementation."""
    baseline = repository_preset("REFERENCE_COMPATIBLE")
    for key, value in baseline.items():
        if key in {"presetId", "description", "arrays", "scoring", "policy", "scalar"}:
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
        if key == "order" and config[key]["mode"] == "byFields":
            order = config[key]
            if (len(order["fields"]) == 1 and order["tiePolicy"] == "ignoreUnspecifiedTies"
                    and any(rule.get("role") == "count" and rule["referenceField"] == order["fields"][0]["field"]
                            for rule in config["computedFields"])):
                value = {**value, "mode": "byFields", "fields": order["fields"]}
                if "feedbackHint" in order:
                    value["feedbackHint"] = order["feedbackHint"]
        if key == "numeric":
            value = {**value, "double": config[key]["double"]}
        if key == "computedFields" and all(
                rule.keys() <= {"referenceField", "role", "numericTolerance"}
                and rule["referenceField"].isidentifier() and rule.get("role") in {"avg", "count", "array", "pushArray"}
                for rule in config[key]):
            value = config[key]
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
        if rule.keys() - {"order", "completeness", "extraWeight", "subsetWeight"}:
            raise UnsupportedCase(f"Unsupported array settings for {path}")
    if config["scoring"]["weights"].keys() - {"MISSING_FIELD", "EXTRA_FIELD", "EXTRA_ARRAY_ITEM"}:
        raise UnsupportedCase("Unsupported issue weight override")

def grade_rows(task_id, case_id, config, reference, student, ref_rows, stud_rows):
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
        rules = {rule["referenceField"]: rule for rule in config["computedFields"]}
        if len(rules) != len(config["computedFields"]):
            raise UnsupportedCase("Computed field names must be unambiguous")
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
    computed = {rule["referenceField"]: rule for rule in config["computedFields"]}
    if len(computed) != len(config["computedFields"]):
        raise UnsupportedCase("Computed field names must be unambiguous")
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
