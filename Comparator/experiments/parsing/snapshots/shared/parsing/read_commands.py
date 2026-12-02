"""Translate a fully inspected find or aggregate into a ReadCommand with BSON arguments."""
from dataclasses import dataclass
from decimal import DecimalException
import re
from bson import json_util
from bson.errors import BSONError
from bson.regex import Regex
from Comparator.experiments.parsing.snapshots.shared.parsing.queries import _STAGES

READ_STAGES = frozenset(_STAGES)
_NUMERIC_TAGS = {"NumberInt": "$numberInt", "NumberLong": "$numberLong", "NumberDecimal": "$numberDecimal"}

@dataclass(frozen=True)
class ReadCommand:
    """Collection, method, arguments, and modifiers for a fully inspected find or aggregate."""
    collection: str
    method: str
    arguments: list
    modifiers: tuple

    @property
    def sort(self):
        """Return the sort argument if present, otherwise None."""
        return next((value for name, value in reversed(self.modifiers) if name == "sort"), None)

def _driver_value(node):
    """Decode a structurally approved AST argument in shell property order."""
    kind = node["type"]
    if kind == "ObjectExpression":
        return {name: _driver_value(value) for name, _, value in node["_ordered_properties"]}
    if kind == "ArrayExpression":
        return [_driver_value(child) for child in node["elements"]]
    if kind == "CallExpression":
        name = node["callee"]["name"]
        return _constructor(name, _driver_value(node["arguments"][0]))
    if kind == "UnaryExpression":
        number = _driver_value(node["argument"])
        return -number if node["operator"] == "-" else number
    if "regex" in node:
        regex = node["regex"]
        if set(regex["flags"]) - set("ims"):
            raise ValueError("Unsupported BSON regex flags")
        return Regex(regex["pattern"], regex["flags"])
    value = node["value"]
    if (value is None and node["raw"] != "null") or (type(value) in (float, int) and abs(value) >= 2 ** 53):
        raise ValueError("Number outside supported range")
    return value

def _constructor(name, value):
    """Validate shell argument ranges and delegate typed scalar conversion to PyMongo."""
    if name in ("ISODate", "ObjectId"):
        if not isinstance(value, str):
            raise ValueError(f"{name} requires a string")
        tag = "$date" if name == "ISODate" else "$oid"
        if name == "ISODate" and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
            value += "T00:00:00Z"
    else:
        tag = _NUMERIC_TAGS[name]
        value = str(value)
        if name in ("NumberInt", "NumberLong"):
            bits = 32 if name == "NumberInt" else 64
            if not re.fullmatch(r"[+-]?[0-9]+", value) or not -(2**(bits-1)) <= int(value) < 2**(bits-1):
                raise ValueError(f"{name} outside supported integer range")
    try:
        return json_util.object_hook({tag: value})
    except (BSONError, DecimalException, OverflowError) as exc:
        raise ValueError(f"Invalid {name} argument") from exc

def read_command(source, analysis):
    """Return a ReadCommand for a fully inspected find or aggregate, or raise ValueError."""
    if len(source.encode()) > 200_000 or not analysis.structural_complete or analysis.api not in {"find", "aggregate"}:
        raise ValueError("Live execution requires one fully inspected find or aggregate")
    if analysis.syntax_tree is None or analysis.source != source:
        raise ValueError("Live source differs from the inspected query")
    chain = analysis.argument_nodes
    base = [_driver_value(node) for node in chain[0][1]]
    modifiers = tuple((method, _driver_value(args[0])) for method, args in chain[1:])
    # promoteValues controls shell result decoding. The live driver already uses canonical EJSON.
    if analysis.api == "aggregate" and len(base) == 2 and base[1] == {"promoteValues": False}:
        base.pop()
    if analysis.api == "aggregate" and (len(base) != 1 or any(
            len(stage) != 1 or next(iter(stage)) not in READ_STAGES for stage in base[0])):
        raise ValueError("Unsupported live pipeline or options")
    return ReadCommand(analysis.collection, analysis.api, base, modifiers)
