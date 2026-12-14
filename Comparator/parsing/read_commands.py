"""Translate a fully inspected read query into a ReadCommand with BSON arguments."""
from dataclasses import dataclass
from decimal import DecimalException
import re
from bson import json_util
from bson.errors import BSONError
from bson.regex import Regex
from Comparator.parsing.ast_nodes import integer, is_number, field_pairs, is_string

READ_METHODS = frozenset({"find", "findOne", "aggregate", "countDocuments", "distinct"})
READ_STAGES = frozenset({"$match", "$project", "$addFields", "$sort", "$skip", "$limit",
                         "$group", "$unwind", "$set", "$count", "$lookup"})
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

def _numeric_value(node):
    """Read a signed JS number within the supported exact-integer range."""
    value = node.get("argument", node)["value"]
    if value is None or abs(value) >= 2 ** 53:
        raise ValueError("Number outside supported range")
    if node.get("operator") == "-":
        return -0.0 if value == 0 else -value
    return value

def _driver_value(node):
    """Decode a structurally approved AST argument in shell property order."""
    kind = node["type"]
    if kind == "ObjectExpression":
        return {name: _driver_value(value) for name, _, value in node["_ordered_properties"]}
    if kind == "ArrayExpression":
        return [_driver_value(child) for child in node["elements"]]
    if kind == "CallExpression":
        name = node["callee"]["name"]
        argument, = node["arguments"]
        value = _numeric_value(argument) if is_number(argument) else argument["value"]
        return _constructor(name, 0 if value == 0 else value)
    if is_number(node):
        value = _numeric_value(node)
        # mongosh writes plain numbers beyond Int32 as BSON doubles, even when integral.
        return float(value) if type(value) is int and not -(2**31) <= value < 2**31 else value
    if "regex" in node:
        regex = node["regex"]
        if set(regex["flags"]) - set("ims"):
            raise ValueError("Unsupported BSON regex flags")
        return Regex(regex["pattern"], regex["flags"])
    return node["value"]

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

def supported_pipeline(analysis):
    """Limit execution to approved stages and the four-string equality form of $lookup."""
    for stage in analysis.argument_nodes[0][1][0]["elements"]:
        (name, payload), = field_pairs(stage)
        if name not in READ_STAGES:
            return False
        if name == "$lookup":
            fields = field_pairs(payload)
            if (fields is None or {k for k, _ in fields} != {"from", "as", "localField", "foreignField"}
                    or not all(is_string(value) for _, value in fields)):
                return False
    return True

def read_command(source, analysis):
    """Return a ReadCommand for a fully inspected find or aggregate, or raise ValueError."""
    if len(source.encode()) > 200_000 or not analysis.structural_complete or analysis.api not in READ_METHODS:
        raise ValueError("Live execution requires one fully inspected read query")
    if analysis.syntax_tree is None or analysis.source != source:
        raise ValueError("Live source differs from the inspected query")
    if analysis.api == "aggregate" and not supported_pipeline(analysis):
        raise ValueError("Unsupported live pipeline or options")
    if any(analysis.command_presence(name) is True for name in ("$where", "$function")):
        raise ValueError("Server-side JavaScript is disabled for live execution")
    chain = analysis.argument_nodes
    base = [_driver_value(node) for node in chain[0][1]]
    # Cursor windows are driver integer parameters, separate from BSON document values.
    modifiers = tuple((method, integer(args[0]) if method in {"skip", "limit"} else _driver_value(args[0]))
                      for method, args in chain[1:])
    # promoteValues controls shell result decoding. The live driver already uses canonical EJSON.
    if analysis.api == "aggregate" and len(base) == 2 and base[1] == {"promoteValues": False}:
        base.pop()
    return ReadCommand(analysis.collection, analysis.api, base, modifiers)

def split_terminal_window(command):
    """Split a terminal window aggregate into its stages, skip, and limit, or raise ValueError."""
    if command.method != "aggregate" or len(command.arguments) != 1 or command.modifiers:
        raise ValueError("Window analysis requires one aggregate pipeline")
    stages = list(command.arguments[0])
    limit = stages.pop()["$limit"] if stages and "$limit" in stages[-1] else None
    skip = stages.pop()["$skip"] if stages and "$skip" in stages[-1] else 0
    if type(skip) is not int or skip < 0 or (limit is not None and (type(limit) is not int or limit <= 0)):
        raise ValueError("Window bounds must be literal integers")
    if not stages or "$sort" not in stages[-1]:
        raise ValueError("Terminal windows require an explicit preceding sort")
    # Only deterministic filters and projections are supported in the shared source.

    def supported(value):
        """Check that a BSON value is supported in a shared source pipeline before the window sort."""
        if isinstance(value, dict):
            return all((not key.startswith("$") or key in {"$in", "$max", "$size"})
                       and supported(item) for key, item in value.items())
        if isinstance(value, list):
            return all(supported(item) for item in value)
        return not (isinstance(value, str) and value.startswith("$$"))

    for stage in stages[:-1]:
        name, expression = next(iter(stage.items()))
        if name not in {"$match", "$project"} or not supported(expression):
            raise ValueError("Unsupported stage before the window sort")
    return stages, skip, limit
