"""Acorn-backed structural inspection, never JavaScript execution."""
from __future__ import annotations
from dataclasses import dataclass, field, replace
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
from subprocess import run
from types import MappingProxyType

from .mql_expressions import NAMED_EXPRESSIONS, POSITIONAL_EXPRESSIONS

_BRIDGE = Path(__file__).with_name("parse_query.cjs")
_APIS = {'find', 'findOne', 'countDocuments', 'aggregate', 'distinct'}
_STAGES = {'$match', '$project', '$addFields', '$sort', '$skip',
           '$limit', '$group', '$unwind', '$set', '$count', '$lookup'}
NESTED_OPERATORS = frozenset({"$where", "$sum", "$function"})
_MAX_LITERAL_DEPTH = 100
_CONSTRUCTORS = {'ObjectId', 'ISODate', 'NumberInt', 'NumberLong', 'NumberDecimal'}

@dataclass(frozen=True)
class Span:
    """Byte offsets into the original UTF-8 query source."""
    start_byte: int
    end_byte: int

@dataclass(frozen=True)
class Command:
    """A recognized query API call or aggregation stage."""
    name: str
    span: Span

@dataclass(frozen=True)
class Window:
    """A literal skip or limit operation in source order."""
    name: str
    value: int
    span: Span

@dataclass(frozen=True)
class SortSpec:
    """A literal sort specification, or None if dynamic or invalid."""
    command: str
    fields: tuple[tuple[str, int], ...] | None
    span: Span

@dataclass(frozen=True)
class QueryAnalysis:
    """Structural facts and limitations found in a query."""
    parse_status: str   # parsed, parse_error, resource_limit
    structural_complete: bool
    collection: str | None = None
    api: str | None = None
    commands: tuple[Command, ...] = ()
    windows: tuple[Window, ...] = ()    # Source order of literal skip/limit operations, if any.
    limitations: tuple[str, ...] = ()
    error_spans: tuple[Span, ...] = ()
    lineage_complete: bool = False  # Always False for now, not yet implemented.
    operators: tuple[Command, ...] = ()
    operators_complete: bool = False
    sorts: tuple[SortSpec, ...] = ()
    syntax_tree: MappingProxyType | None = field(default=None, repr=False, compare=False)
    source: str | None = field(default=None, repr=False, compare=False)
    argument_nodes: tuple = field(default=(), repr=False, compare=False)

    def command_presence(self, name: str) -> bool | None:
        """Tri-state structural fact. None must never be treated as absence."""
        if self.parse_status != 'parsed':
            return None
        if any(command.name == name for command in self.commands):
            return True
        if name in NESTED_OPERATORS:
            if any(operator.name == name for operator in self.operators):
                return True
            return False if self.structural_complete and self.operators_complete else None
        if name not in _STAGES | _APIS | {"sort", "skip", "limit"}:
            return None
        return False if self.structural_complete else None

def _span(node):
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

def _pairs(node):
    """Expose document fields in source order."""
    props = node.get("_ordered_properties")
    return None if props is None else [(name, value) for name, _, value in props]

def _number(node):
    """Recognize a JavaScript number, including a signed numeric literal."""
    if node["type"] == "UnaryExpression":
        if node["operator"] not in ("+", "-"):
            return False
        node = node["argument"]
    return (node["type"] == "Literal" and "bigint" not in node
            and (type(node["value"]) in (int, float) or (node["value"] is None and node["raw"] != "null")))

def _string(node):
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
    if kind == "UnaryExpression" and _number(node):
        return 0
    if kind == "CallExpression":
        args = node["arguments"]
        if (not node["optional"] and node["callee"]["type"] == "Identifier"
                and node["callee"]["name"] in _CONSTRUCTORS and len(args) == 1
                and (_string(args[0]) or _number(args[0]))):
            return 0
    return _MAX_LITERAL_DEPTH + 1

def _literal(node):
    return _literal_height(node) <= _MAX_LITERAL_DEPTH

def _integer(node):
    """Validate the written decimal window without rounding through a JS double."""
    if not _number(node):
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

def _sort_spec(method, node, call):
    """Return a literal sort specification, or None if dynamic or invalid."""
    pairs = _pairs(node) if node is not None else None
    fields = []
    for key, value in pairs or ():
        direction = _integer(value)
        if direction not in (-1, 1):
            return SortSpec(method, None, _span(call))
        fields.append((key, direction))
    return SortSpec(method, tuple(fields) if fields else None, _span(call))

def _operators(node, context, found):
    """Inspect a literal object or array for supported operators, and record their source spans."""
    if node is None:
        return False
    if node["type"] == "ArrayExpression":
        complete = True
        for child in node["elements"]:
            complete &= _operators(child, context, found)
        return complete
    if node["type"] != "ObjectExpression":
        return _literal(node)
    properties = node.get("_ordered_properties")
    if properties is None:
        return False
    complete = True
    for key, key_node, value in properties:
        if context == "filter":
            if key == "$where":
                found.append(Command(key, _span(key_node)))
            elif key in {"$and", "$or", "$nor"}:
                complete &= _operators(value, "filter", found)
            elif key == "$expr":
                complete &= _operators(value, "expression", found)
            elif key.startswith("$"):
                complete = False
            elif value["type"] == "ObjectExpression":
                # A literal embedded document is data. Only selector operands use query grammar.
                for op, arg in _pairs(value) or ():
                    if op == "$elemMatch":
                        complete &= _operators(arg, "filter", found)
                    elif op.startswith("$") and op not in {"$eq", "$ne", "$in", "$nin", "$lt", "$lte", "$gt", "$gte",
                                                           "$exists", "$regex", "$options", "$type", "$size"}:
                        complete = False
        elif context == "fields":
            complete &= _operators(value, "expression", found)
        elif key in {"$literal", "$const"}:
            continue
        elif key == "$function":
            found.append(Command(key, _span(key_node)))
            for param, arg in _pairs(value) or ():
                if param == "args":
                    complete &= _operators(arg, "expression", found)
        elif key == "$cond" and value["type"] == "ArrayExpression":
            # MongoDB also accepts the positional if/then/else form.
            complete &= _operators(value, "expression", found)
        elif key in NAMED_EXPRESSIONS:
            complete &= _named_operators(key, value, found)
        elif not key.startswith("$") or key in POSITIONAL_EXPRESSIONS or key == "$push":
            if key == "$sum":
                found.append(Command(key, _span(key_node)))
            complete &= _operators(value, "expression", found)
        else:
            complete = False
    return complete

def _named_operators(operator, value, found):
    required, roles = NAMED_EXPRESSIONS[operator]
    properties = value.get("_ordered_properties")
    if properties is None:
        return False
    present = {name for name, _, _ in properties}
    if not set(required) <= present:
        return False
    complete = present <= roles.keys()
    for name, _, argument in properties:
        role = roles.get(name)
        if role == "expression":
            complete &= _operators(argument, role, found)
        elif role == "fields":
            complete &= argument["type"] == "ObjectExpression" and _operators(argument, role, found)
        elif role == "string":
            complete &= _string(argument)
        # Sort keys and variable names contain no expression operands.
    return complete

def analyze_query(source: str, *, max_bytes: int = 200_000) -> QueryAnalysis:
    """Inspect a bounded query and report only proven structural facts."""
    return analyze_queries((source,), max_bytes=max_bytes)[0]

def analyze_queries(sources, *, max_bytes=200_000):
    """Inspect each source independently, sharing one Acorn process for the call."""
    if max_bytes < 1:
        raise ValueError("max_bytes must be positive")
    pending = []
    reports = []
    for source in sources:
        if not isinstance(source, str):
            raise TypeError("source must be str")
        if len(source.encode("utf-8")) > max_bytes:
            reports.append(QueryAnalysis("resource_limit", False, limitations=("source_byte_limit",)))
        else:
            pending.append((len(reports), source))
            reports.append(None)
    if pending:
        payload = json.dumps([source for _, source in pending]).encode()
        result = run(["node", str(_BRIDGE)], input=payload, capture_output=True,
                     timeout=5 * len(pending), check=True)
        for (index, source), line in zip(pending, result.stdout.splitlines(), strict=True):
            reports[index] = _analysis(source, line)
    return tuple(reports)

def _analysis(source, line):
    """Interpret one independent response and retain offsets relative to that source."""
    try:
        response = json.loads(line, object_hook=_freeze)
        if "error" in response:
            return QueryAnalysis("parse_error", False, error_spans=(Span(*response["error"]),), source=source)
        if "tree" in response:
            tree = response["tree"]
            return replace(_inspect(tree), syntax_tree=tree, source=source)
    except RecursionError:
        pass
    return QueryAnalysis("resource_limit", False, limitations=("analysis_depth_limit",), source=source)

def _freeze(fields):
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

def _inspect(root):
    """Inspect a direct query expression and its supported call chain."""
    statements = root["body"]
    if len(statements) != 1 or statements[0]["type"] != "ExpressionStatement":
        return QueryAnalysis('parsed', False, limitations=('requires_one_direct_query_expression',))
    node = statements[0]["expression"]
    chain = []
    while node["type"] == "CallExpression":
        fn = node["callee"]
        if (fn["type"] != "MemberExpression" or fn["computed"] or fn["optional"]
                or node["optional"] or fn["property"]["type"] != "Identifier"):
            break
        chain.append((fn["property"]["name"], node["arguments"], node))
        node = fn["object"]
    if not chain or node["type"] != "MemberExpression":
        return QueryAnalysis('parsed', False, limitations=('unsupported_query_root',))
    if (node["computed"] or node["optional"] or node["object"].get("name") != "db"
            or node["property"]["type"] != "Identifier"):
        return QueryAnalysis('parsed', False, limitations=('unsupported_collection_access',))
    collection = node["property"]["name"]
    # Restore source order after tracing the outermost call first.
    chain.reverse()
    api, arguments, call = chain[0]
    if api not in _APIS:
        return QueryAnalysis('parsed', False, collection, limitations=('unsupported_api',))
    commands = [Command(api, _span(call))]
    windows = []
    operators = []
    operators_complete = True
    sorts = []
    limitations = []
    # Inspect literal stages only for aggregation pipelines, and literal query arguments for other APIs.
    if api == 'aggregate':
        if len(arguments) == 2:
            options = _pairs(arguments[1])
            if (options is None or len(options) != 1 or options[0][0] != 'promoteValues'
                    or options[0][1].get("value") is not False):
                limitations.append('unsupported_aggregate_options')
        if (len(arguments) not in (1, 2) or arguments[0]["type"] != "ArrayExpression"
                or None in arguments[0]["elements"]):
            limitations.append('requires_literal_pipeline')
        else:
            for stage in arguments[0]["elements"]:
                pairs = _pairs(stage)
                if pairs is None or len(pairs) != 1:
                    limitations.append('unsupported_stage_shape')
                    continue
                name, payload = pairs[0]
                commands.append(Command(name, _span(stage)))
                # Nested lookup pipelines require separate scope and command tracking.
                simple_lookup = name != '$lookup' or (
                        (fields := _pairs(payload)) is not None
                        and {key for key, _ in fields} == {'from', 'localField', 'foreignField', 'as'}
                        and all(_string(value) for _, value in fields))
                if name not in _STAGES or not simple_lookup or not _literal(payload):
                    limitations.append('unsupported_stage_or_argument')
                if name in {"$group", "$project", "$set", "$addFields", "$match"}:
                    context = "filter" if name == "$match" else "fields"
                    operators_complete &= _operators(payload, context, operators)
                if name == "$sort":
                    sorts.append(_sort_spec(name, payload, stage))
                if name in ('$limit', '$skip'):
                    value = _integer(payload)
                    if value is None or value < (1 if name == '$limit' else 0):
                        limitations.append('unsupported_window_value')
                    else:
                        windows.append(Window(name, value, _span(stage)))
    elif api == 'distinct':
        if (len(arguments) not in (1, 2) or not _string(arguments[0])
                or (len(arguments) == 2 and (arguments[1]["type"] != "ObjectExpression"
                                             or not _literal(arguments[1])))):
            limitations.append('requires_literal_distinct_arguments')
    else:
        max_args = 2 if api in ('find', 'findOne') else 1
        if len(arguments) > max_args or any(arg["type"] != "ObjectExpression"
                                            or not _literal(arg) for arg in arguments):
            limitations.append('requires_literal_query_arguments')
    if api != "aggregate":
        query_args = arguments[1:] if api == "distinct" else arguments
        if query_args:
            operators_complete &= _operators(query_args[0], "filter", operators)
        if len(query_args) > 1:
            # Find projections also allow special projection operators with their own grammar.
            operators_complete &= _operators(query_args[1], "fields", operators)
    # Retain only the supported cursor chain methods, and validate their literal arguments.
    for method, arguments, call in chain[1:]:
        if api != 'find' or method not in ('sort', 'skip', 'limit'):
            limitations.append('unsupported_cursor_chain')
            continue
        commands.append(Command(method, _span(call)))
        if method == 'sort':
            sorts.append(_sort_spec(method, arguments[0] if len(arguments) == 1 else None, call))
        if len(arguments) != 1:
            limitations.append('unsupported_cursor_arguments')
        elif method == 'sort':
            if arguments[0]["type"] != "ObjectExpression" or not _literal(arguments[0]):
                limitations.append('requires_literal_sort')
        else:
            value = _integer(arguments[0])
            if value is None or value < 0:
                limitations.append('unsupported_window_value')
            else:
                windows.append(Window(method, value, _span(call)))
    return QueryAnalysis('parsed', not limitations, collection, api, tuple(commands),
                         tuple(windows), tuple(dict.fromkeys(limitations)), operators=tuple(operators),
                         operators_complete=operators_complete and not limitations, sorts=tuple(sorts),
                         argument_nodes=tuple((name, args) for name, args, _ in chain))
