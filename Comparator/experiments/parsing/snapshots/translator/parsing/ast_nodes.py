"""Ordered ESTree properties, source locations and bounded literal validation."""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from types import MappingProxyType

_MAX_LITERAL_DEPTH = 100
_CONSTRUCTORS = {'ObjectId', 'ISODate', 'NumberInt', 'NumberLong', 'NumberDecimal'}

@dataclass(frozen=True)
class Span:
    """Byte offsets into the original UTF-8 query source."""
    start_byte: int
    end_byte: int

def span(node):
    """Return the byte range reported by the parser bridge."""
    return Span(node["start"], node["end"])

def _ordered_properties(node):
    """Return ordered, unambiguous literal properties, retaining key nodes for diagnostics."""
    properties = []
    seen = set()
    for prop in node["properties"]:
        if (prop["type"] != "Property" or prop["kind"] != "init" or prop["computed"]
                or prop["method"] or prop["shorthand"]):
            return None
        key = prop["key"]
        name = key.get("name") if key["type"] == "Identifier" else key.get("value")
        if not isinstance(name, str) or name in seen or name == "__proto__":
            return None
        seen.add(name)
        properties.append((name, key, prop["value"]))
    return tuple(properties)

def field_pairs(node):
    """Expose document fields in source order."""
    props = node.get("_ordered_properties")
    return None if props is None else [(name, value) for name, _, value in props]

def is_number(node):
    """Recognize a JavaScript number, including a signed numeric literal."""
    if node["type"] == "UnaryExpression":
        if node["operator"] not in ("+", "-"):
            return False
        node = node["argument"]
    return (node["type"] == "Literal" and "bigint" not in node
            and (type(node["value"]) in (int, float) or (node["value"] is None and node["raw"] != "null")))

def is_string(node):
    """Return whether the node is a literal string."""
    return node["type"] == "Literal" and isinstance(node["value"], str)

def _literal_height(node):
    """Count nested literal containers, with unsupported syntax above the depth limit."""
    if node is None:
        return _MAX_LITERAL_DEPTH + 1
    kind = node["type"]
    if kind in ("ObjectExpression", "ArrayExpression"):
        return node["_literal_height"]
    if kind == "Literal" and "bigint" not in node:
        return 0
    if kind == "UnaryExpression" and is_number(node):
        return 0
    if kind == "CallExpression":
        args = node["arguments"]
        if (not node["optional"] and node["callee"]["type"] == "Identifier"
                and node["callee"]["name"] in _CONSTRUCTORS and len(args) == 1
                and (is_string(args[0]) or is_number(args[0]))):
            return 0
    return _MAX_LITERAL_DEPTH + 1

def is_literal(node):
    """Check the cached nesting depth and supported literal syntax."""
    return _literal_height(node) <= _MAX_LITERAL_DEPTH

def integer(node):
    """Validate the written decimal window without rounding through a JS double."""
    if not is_number(node):
        return None
    literal = node.get("argument", node)
    try:
        number = Decimal(node.get("operator", "") + literal["raw"])
        # Legacy octal literals may have a different Acorn value than their decimal spelling.
        if (number.is_finite() and number.copy_abs() == literal["value"]
                and number == number.to_integral_value() and -(2**53 - 1) <= number <= 2**53 - 1):
            return int(number)
    except InvalidOperation:
        pass
    return None

def freeze_node(fields):
    """Protect inspected nodes and argument order from mutation before live execution."""
    node = {k: tuple(v) if isinstance(v, list) else v for k, v in fields.items()}
    # JSON object_hook visits children first. Inspect each container once and keep
    # its ordered fields for both semantic inspection and BSON translation.
    kind = node.get("type")
    if kind == "ObjectExpression":
        properties = node["_ordered_properties"] = _ordered_properties(node)
        node["_literal_height"] = (_MAX_LITERAL_DEPTH + 1 if properties is None else
                                   1 + max((_literal_height(v) for _, _, v in properties), default=-1))
    elif kind == "ArrayExpression":
        node["_literal_height"] = 1 + max(map(_literal_height, node["elements"]), default=-1)
    return MappingProxyType(node)
