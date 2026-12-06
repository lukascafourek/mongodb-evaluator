"""Checks whether a configuration is supported by this evaluation implementation."""
from Comparator.evaluation.contracts.configuration import repository_preset
from Comparator.evaluation.model import UnsupportedCase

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
