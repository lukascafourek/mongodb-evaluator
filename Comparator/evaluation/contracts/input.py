"""Decisions for invalid input and unavailable execution on a single dataset."""
from jsonschema import Draft202012Validator
from referencing import Registry, Resource
from Comparator.evaluation.contracts.configuration import COMMON, CONFIG_SCHEMA, ConfigurationError, read_json, resolve
from Comparator.evaluation.contracts.output import configuration_decision
from Comparator.evaluation.model import UnsupportedCase

REGISTRY = Registry().with_resource("comparison_config_schema.json", Resource.from_contents(CONFIG_SCHEMA))
INPUT = Draft202012Validator(read_json(COMMON / "comparator_input_schema.json"), registry=REGISTRY)

def protocol_decision(request, analyze_query):
    """Return a nonnumeric protocol verdict with the proven diagnostic for an unavailable grade on a single dataset."""
    error = next((error for error in INPUT.iter_errors(request)
                  if list(error.absolute_path)[:1] != ["configuration"]), None)
    if error is not None:
        path = error.json_path.removeprefix("$.")
        if error.validator == "required":
            missing = next(key for key in error.validator_value if key not in error.instance)
            path = missing if path == "$" else f"{path}.{missing}"
        return configuration_decision(ConfigurationError(error.message, code="INVALID_COMPARATOR_INPUT", path=path))
    try:
        config = resolve(request["taskId"], request["configuration"]).settings
    except ConfigurationError as exc:
        return configuration_decision(exc)
    if len(request["datasets"]) != 1:
        raise UnsupportedCase("Protocol decision requires one dataset")
    dataset, = request["datasets"]
    reference = dataset["reference"]["execution"]
    student = dataset["student"]["execution"]
    if student["status"] != "infrastructureError" or reference["status"] not in {"success", "syntaxError"}:
        raise UnsupportedCase("Unsupported execution evidence for an unavailable grade")
    issues = []
    verdict, weight = "NEEDS_REVIEW", None
    if reference["status"] == "syntaxError":
        if (reference.get("source") != "parser"
                or analyze_query(request["referenceQuery"]["source"]).parse_status != "parse_error"):
            raise UnsupportedCase("Unconfirmed reference syntax error")
        verdict = "CONFIG_ERROR"
        issues.append({"code": "INVALID_REFERENCE_QUERY", "weight": None})
    policy = config["policy"]
    if policy["forbiddenCommands"] or policy["requireEffectiveCommands"] or policy["commandDetection"] != "structural":
        raise UnsupportedCase("Unsupported command policy for unavailable execution")
    analysis = analyze_query(request["studentQuery"]["source"])
    # Missing execution leaves structural evidence available; a reference error retains precedence.
    for command in policy["requiredCommands"]:
        if analysis.command_presence(command) is False:
            issues.append({"code": "REQUIRED_COMMAND_MISSING", "weight": 0, "command": command})
            if verdict != "CONFIG_ERROR":
                verdict, weight = "INCORRECT", 0
    issues.append({"code": "EVALUATION_UNAVAILABLE", "weight": None})
    return {"verdict": verdict, "weight": weight, "issues": issues, "executionStatus": "unavailable"}
