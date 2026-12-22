"""Checks whether a configuration is supported by this evaluation implementation."""
from Comparator.evaluation.contracts.configuration import repository_preset
from Comparator.evaluation.model import UnsupportedCase

def supported_order(config, baseline):
    """Allow only order modes that are compatible with the comparison paths."""
    order = config["order"]
    if order["mode"] == "byFields":
        if len(order["fields"]) != 1 or order["tiePolicy"] != "ignoreUnspecifiedTies":
            return baseline
        name = order["fields"][0]["field"]
        count = any(rule.get("role") == "count" and rule["referenceField"] == name for rule in config["computedFields"])
        if not count and config["window"]["mode"] != "required":
            return baseline
        baseline = {**baseline, "fields": order["fields"]}
    elif order["mode"] != "matchReferenceOrder":
        return baseline
    allowed = {**baseline, "mode": order["mode"]}
    if "feedbackHint" in order:
        allowed["feedbackHint"] = order["feedbackHint"]
    return allowed

def supported_metrics(config, baseline):
    """Only allow metrics that are compatible with the comparison paths."""
    rules = config["computedFields"]
    if len(rules) == 1 and rules[0].get("requireDerivedValue"):
        rule = rules[0]
        return (rule.get("isPrimaryGoal") and rule.keys() == {"referenceField", "requireDerivedValue", "isPrimaryGoal"}
                and config["order"]["mode"] == "ignore" and config["window"]["mode"] == "none"
                and config["projection"] == baseline["projection"])
    for rule in rules:
        if not rule["referenceField"].isidentifier():
            return False
        if rule.get("dataType") == "int" and "isPrimaryGoal" in rule:
            if rule.keys() - {"referenceField", "dataType", "isPrimaryGoal", "allowDifferentName", "allowedAliases"}:
                return False
        elif (rule.keys() - {"referenceField", "role", "numericTolerance"}
              or rule.get("role") not in {"avg", "count", "array", "pushArray", "secondary"}):
            return False
    return True

def _supported_window(config, baseline):
    """Allow only window modes that are compatible with the comparison paths."""
    window = config["window"]
    default = baseline["window"]
    if window["mode"] != "required" or window["limit"] is None or config["projection"] != baseline["projection"]:
        return default
    allowed = {**default, "mode": "required", "skip": window["skip"], "limit": window["limit"]}
    if window["referenceResultIsWindowed"] and window["fullReferenceFile"] == "ref_full_result.out":
        allowed.update(referenceResultIsWindowed=True, fullReferenceFile="ref_full_result.out")
    return allowed

def _supported_projection(projection, default):
    """Allow only projection modes that are compatible with the comparison paths."""
    modes = {"ignore", "exactReferenceShape"}
    if projection["mode"] not in modes:
        return default
    for rule in projection["paths"].values():
        if rule.keys() - {"mode", "requiredFields"} or rule.get("mode") not in modes:
            return default
        if not all(name.isidentifier() for name in rule.get("requiredFields", ())):
            return default
    return {**default, "mode": projection["mode"], "paths": projection["paths"]}

def check_support(config, supported_commands):
    """Reject configurations that are not supported by this evaluation implementation."""
    baseline = repository_preset("REFERENCE_COMPATIBLE")
    allowed = dict(baseline)
    allowed["window"] = _supported_window(config, baseline)
    allowed["projection"] = _supported_projection(config["projection"], baseline["projection"])
    allowed["order"] = supported_order(config, baseline["order"])
    if config["input"]["format"] in {"json", "extendedJson"}:
        allowed["input"] = {**baseline["input"], "format": config["input"]["format"]}
    if not config["analysis"]["fieldLineage"] and not config["computedFields"]:
        allowed["analysis"] = {**baseline["analysis"], "fieldLineage": False}
    allowed["numeric"] = {**baseline["numeric"], "double": config["numeric"]["double"]}
    if supported_metrics(config, baseline):
        allowed["computedFields"] = config["computedFields"]
    if all(rule.keys() <= {"missingWeight"} for rule in config["regularFields"].values()):
        allowed["regularFields"] = config["regularFields"]
    defaults = baseline["fieldDefaults"]
    regular = {**defaults["regularField"], "missingWeight": config["fieldDefaults"]["regularField"]["missingWeight"]}
    allowed["fieldDefaults"] = {**defaults, "regularField": regular}
    for key, value in allowed.items():
        if key in {"presetId", "description", "arrays", "scoring", "policy", "scalar"}:
            continue
        if config[key] != value:
            raise UnsupportedCase(f"Unsupported settings for {key}")
    policy = config["policy"]
    if policy["commandDetection"] != "structural" or policy["requireEffectiveCommands"]:
        raise UnsupportedCase("Only structural command policies are supported")
    requested = set(policy["requiredCommands"]) | set(policy["forbiddenCommands"])
    unknown = requested - supported_commands
    if unknown:
        raise UnsupportedCase(f"Unsupported command policy: {sorted(unknown)}")
    arrays = config["arrays"]
    for path, rule in arrays["paths"].items():
        if rule.keys() - {"order", "completeness", "extraWeight", "subsetWeight"}:
            raise UnsupportedCase(f"Unsupported array settings for {path}")
    if config["scoring"]["weights"].keys() - {"MISSING_FIELD", "EXTRA_FIELD", "EXTRA_ARRAY_ITEM"}:
        raise UnsupportedCase("Unsupported issue weight override")
