"""Resolve a sparse task configuration against a validated preset."""
import csv
from copy import deepcopy
from decimal import Decimal
from math import isfinite
from types import MappingProxyType
from Comparator import strict_json
from dataclasses import dataclass
from pathlib import Path
from functools import lru_cache
from mergedeep import Strategy, merge as merge_settings
from jsonschema import Draft202012Validator, ValidationError, validators

COMMON = Path(__file__).resolve().parents[2] / "common"

def read_json(path):
    """Read UTF-8 JSON and reject duplicate keys and nonstandard numeric constants."""
    try:
        return strict_json.loads(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        raise ValueError(f"{path}: {exc}") from exc

CONFIG_SCHEMA = read_json(COMMON / "comparison_config_schema.json")

def _finite_number(checker, value):
    """JSON Schema type checker for finite numbers, rejecting NaN and Infinity."""
    if isinstance(value, float) and not isfinite(value):
        return False
    if isinstance(value, Decimal) and not value.is_finite():
        return False
    return Draft202012Validator.TYPE_CHECKER.is_type(value, "number")

ConfigValidator = validators.extend(
    Draft202012Validator,
    type_checker=Draft202012Validator.TYPE_CHECKER.redefine("number", _finite_number))

@lru_cache(maxsize=3)
def _config_validator(definition):
    """Return a cached validator for the requested schema definition."""
    schema = {**CONFIG_SCHEMA, "$ref": f"#/$defs/{definition}"}
    return ConfigValidator(schema)

def validate_config(value, definition):
    """Validate a configuration against the requested schema definition."""
    _config_validator(definition).validate(value)

class ConfigurationError(ValueError):
    """Exception for invalid task configuration, with fields for the proven cause and location."""

    def __init__(self, message, *, code="INVALID_COMPARISON_CONFIG", path=None,
                 field=None, command=None, task_id=None, case_id=None):
        """Attach the proven cause and location to the exception."""
        super().__init__(message)
        self.code = code
        self.path = path
        self.field = field
        self.command = command
        self.task_id = task_id
        self.case_id = case_id

def validate_task_config(value, definition):
    """Validate a task configuration and raise a ConfigurationError with the proven cause and location."""
    try:
        validate_config(value, definition)
    except ValidationError as exc:
        parts = list(exc.absolute_path)
        path = exc.json_path.removeprefix("$.")
        code = "INVALID_COMPARISON_CONFIG"
        field = None
        tolerance = {"absoluteTolerance", "relativeTolerance", "integerTolerance",
                     "numericTolerance", "systemFloatTolerance", "roundingTolerance"}
        if parts and parts[-1] in tolerance:
            code = "INVALID_NUMERIC_TOLERANCE"
            if parts[0] == "computedFields" and len(parts) == 3:
                reference = value["computedFields"][parts[1]].get("referenceField")
                field = reference if isinstance(reference, str) else None
        elif parts and parts[0] in {"window", "order", "projection"}:
            # Older fixtures use field for these configuration paths.
            field = path
        raise ConfigurationError(exc.message, code=code, path=path, field=field) from exc

def merge(base, override):
    """Overlay dictionaries into a fresh configuration, replacing lists as units."""
    return merge_settings({}, base, override, strategy=Strategy.REPLACE)

@dataclass(frozen=True)
class ResolvedConfig:
    """Validated settings and the origin of each configuration leaf."""
    settings: dict
    # Leaf paths map to "task", "preset", "case", or "legacyDefault".
    origins: dict[tuple[str, ...], str]

def leaf_paths(data, prefix=()):
    """Yield paths to scalar values, lists and empty objects."""
    for key, value in data.items():
        path = (*prefix, key)
        if isinstance(value, dict) and value:
            yield from leaf_paths(value, path)
        else:
            yield path

@lru_cache(maxsize=None)
def _repository_preset(name):
    """Load and validate the private template once per preset."""
    preset = read_json(COMMON / f"preset_{name.lower()}.json")
    validate_config(preset, "preset")
    return preset

def repository_preset(name):
    """Return independent settings so callers cannot mutate the cached template."""
    return deepcopy(_repository_preset(name))

def resolve(task_id, override, preset=None):
    """Apply a preset to a sparse task configuration, validating the result and returning the origin of each leaf."""
    validate_task_config(override, "taskConfig")
    if override.get("taskId", task_id) != task_id:
        raise ConfigurationError("Configuration and case taskId differ", path="taskId")
    name = override.get("preset", "REFERENCE_COMPATIBLE")
    if preset is None:
        preset = _repository_preset(name)
        if preset["presetId"] != name:
            raise RuntimeError("Repository preset identifier differs from its filename")
    else:
        validate_task_config(preset, "preset")
        if preset["presetId"] != name:
            raise ConfigurationError("Requested preset and supplied preset differ", path="preset")
    base = {k: v for k, v in preset.items() if k not in ("presetId", "description")}
    result = merge(base, {**override, "preset": name, "taskId": task_id})
    validate_task_config(result, "resolvedConfig")
    policy = result["policy"]
    contradictory = set(policy["requiredCommands"]) & set(policy["forbiddenCommands"])
    if contradictory:
        raise ConfigurationError("A command is both required and forbidden",
                                 code="CONFIG_CONTRADICTORY_COMMANDS", command=min(contradictory))
    order = result["order"]
    if order["mode"] == "byFields":
        fields = [item["field"] for item in order["fields"]]
        if not fields or len(set(fields)) != len(fields):
            raise ConfigurationError("byFields requires nonempty, unique sort fields", path="order.fields")
    window = result["window"]
    if window["mode"] == "required" and window["limit"] is None and window["skip"] is None:
        raise ConfigurationError("A required window needs a limit or skip", path="window")
    if window["mode"] == "unorderedLimit" and window["limit"] is None:
        raise ConfigurationError("unorderedLimit requires a limit", path="window.limit")
    unknown = result["scoring"]["weights"].keys() - issue_catalog().keys()
    if unknown:
        raise ConfigurationError(f"Unknown scoring codes: {sorted(unknown)}", path="scoring.weights")
    explicit_paths = set(leaf_paths(override))
    origins = {path: "task" if path in explicit_paths else "preset" for path in leaf_paths(result)}
    if "taskId" not in override:
        origins[("taskId",)] = "case"
    if "preset" not in override:
        origins[("preset",)] = "legacyDefault"
    return ResolvedConfig(result, origins)

@lru_cache(maxsize=1)
def issue_catalog():
    """Keep a cached mapping of issue codes to severity levels and default weights."""
    catalog = {}
    with (COMMON / "issue_coefficients.csv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            code, severity = row["issue_code"], row["severity"]
            choices = catalog.setdefault(code, {})
            if severity in choices:
                raise ValueError(f"Duplicate coefficient for {code} ({severity})")
            choices[severity] = row["default_weight"]
    return MappingProxyType({code: MappingProxyType(rules) for code, rules in catalog.items()})
