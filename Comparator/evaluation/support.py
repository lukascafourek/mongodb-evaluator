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

def check_support(config, supported_commands):
    """Raise UnsupportedCase if the configuration is not supported by this evaluation implementation."""
    baseline = repository_preset("REFERENCE_COMPATIBLE")
    for key, value in baseline.items():
        if key in {"presetId", "description", "arrays", "scoring", "policy", "scalar"}:
            continue
        if key == "window" and config[key]["mode"] == "required":
            window = config[key]
            if window["limit"] is not None and config["projection"] == baseline["projection"]:
                value = {**value, "mode": "required", "skip": window["skip"], "limit": window["limit"]}
                if window["referenceResultIsWindowed"] and window["fullReferenceFile"] == "ref_full_result.out":
                    value.update(referenceResultIsWindowed=True, fullReferenceFile="ref_full_result.out")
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
        if key == "order":
            value = supported_order(config, value)
        if key == "analysis" and not config[key]["fieldLineage"] and not config["computedFields"]:
            value = {**value, "fieldLineage": False}
        if key == "numeric":
            value = {**value, "double": config[key]["double"]}
        if key == "computedFields" and supported_metrics(config, baseline):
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
