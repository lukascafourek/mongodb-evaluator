"""Tree-sitter backed structural inspection, never JavaScript execution."""
from __future__ import annotations
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import json
from tree_sitter import Language, Parser
import tree_sitter_javascript

_LANGUAGE = Language(tree_sitter_javascript.language())
_APIS = {'find', 'findOne', 'countDocuments', 'aggregate'}
_STAGES = {'$match', '$project', '$addFields', '$sort', '$skip', '$limit', '$group', '$unwind'}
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

    def command_presence(self, name: str) -> bool | None:
        """Tri-state structural fact. None must never be treated as absence."""
        if self.parse_status != 'parsed':
            return None
        if any(command.name == name for command in self.commands):
            return True
        return False if self.structural_complete else None

def _children(node):
    """Get named syntax children, excluding comments."""
    return [child for child in node.named_children if child.type != 'comment']

def _text(node):
    """Decode a node's original UTF-8 source text."""
    return node.text.decode('utf-8')

def _span(node):
    """Return a node's byte range in the source."""
    return Span(node.start_byte, node.end_byte)

def _key(node):
    """Extract a static property name, or reject unsupported key syntax."""
    if node.type in ('property_identifier', 'identifier'):
        text = _text(node)
        return None if '\\' in text else text
    if node.type == 'string':
        text = _text(node)
        if text.startswith('"'):
            try:
                return json.loads(text)
            except ValueError:
                return None
        # Support single-quoted keys for convenience, but do not evaluate escapes.
        if '\\' not in text:
            return text[1:-1]
    return None

def _pairs(node):
    """Extract unique static object properties, or return None."""
    if node.type != 'object':
        return None
    pairs = []
    seen = set()
    for pair in _children(node):
        if pair.type != 'pair':
            return None
        key = _key(pair.child_by_field_name('key'))
        if key is None or key in seen or key == '__proto__':
            return None
        seen.add(key)
        pairs.append((key, pair.child_by_field_name('value')))
    return pairs

def _literal(node, depth=0):
    """Recognize supported literal syntax without evaluating expressions."""
    if depth > 100:
        return False
    if node.type in ('string', 'number', 'true', 'false', 'null', 'regex'):
        return True
    if node.type == 'unary_expression':
        parts = _children(node)
        return len(parts) == 1 and parts[0].type == 'number' and _text(node).lstrip()[0] in '+-'
    if node.type == 'array':
        # Reject sparse arrays and spread elements, but allow empty arrays.
        return (not any(c.type == 'spread_element' for c in _children(node))
                and all(_literal(child, depth + 1) for child in _children(node)) and not _has_hole(node))
    if node.type == 'object':
        pairs = _pairs(node)
        return pairs is not None and all(_literal(v, depth + 1) for _, v in pairs)
    if node.type == 'call_expression':
        fn = node.child_by_field_name('function')
        args = node.child_by_field_name('arguments')
        return (fn.type == 'identifier' and _text(fn) in _CONSTRUCTORS
                and args is not None and len(_children(args)) == 1
                and _children(args)[0].type in ('string', 'number', 'unary_expression')
                and _literal(_children(args)[0], depth + 1))
    return False

def _has_hole(node):
    """Detect sparse arrays from syntax tokens rather than source commas."""
    previous = '['
    for child in node.children[1:-1]:
        if child.type == 'comment':
            continue
        if child.type == ',' and previous in ('[', ','):
            return True
        previous = child.type
    return False

def _integer(node):
    """Read a safe integral window argument without floating-point loss."""
    if node.type not in ('number', 'unary_expression'):
        return None
    try:
        number = Decimal(_text(node).replace(' ', ''))
        if (not number.is_finite() or number != number.to_integral_value()
                or number < -(2**53 - 1) or number > 2**53 - 1):
            return None
        return int(number)
    except InvalidOperation:
        return None

def analyze_query(source: str, *, max_bytes: int = 200_000) -> QueryAnalysis:
    """Inspect a bounded query and report only proven structural facts."""
    if not isinstance(source, str):
        raise TypeError('source must be str')
    if max_bytes < 1:
        raise ValueError('max_bytes must be positive')
    raw = source.encode('utf-8')
    if len(raw) > max_bytes:
        return QueryAnalysis('resource_limit', False, limitations=('source_byte_limit',))
    root = Parser(_LANGUAGE).parse(raw).root_node
    if root.has_error:
        pending = [root]
        errors = []
        while pending:
            node = pending.pop()
            if node.is_error or node.is_missing:
                errors.append(_span(node))
            else:
                pending.extend(reversed(node.children))
        return QueryAnalysis('parse_error', False, error_spans=tuple(errors))
    try:
        return _inspect(root)
    except RecursionError:
        return QueryAnalysis('resource_limit', False, limitations=('analysis_depth_limit',))

def _inspect(root):
    """Inspect a direct query expression and its supported call chain."""
    statements = _children(root)
    if len(statements) != 1 or statements[0].type != 'expression_statement':
        return QueryAnalysis('parsed', False, limitations=('requires_one_direct_query_expression',))
    node = _children(statements[0])[0]
    # Walk backwards through chained calls to reach the collection API.
    chain = []
    while node.type == 'call_expression':
        fn = node.child_by_field_name('function')
        args = node.child_by_field_name('arguments')
        if fn is None or fn.type != 'member_expression' or args is None:
            break
        if any(c.type == 'optional_chain' for c in fn.children + node.children):
            break
        prop = fn.child_by_field_name('property')
        method = _key(prop) if prop else None
        chain.append((method, args, node))
        node = fn.child_by_field_name('object')
    if not chain or node.type != 'member_expression':
        return QueryAnalysis('parsed', False, limitations=('unsupported_query_root',))
    obj = node.child_by_field_name('object')
    prop = node.child_by_field_name('property')
    if obj is None or obj.type != 'identifier' or _text(obj) != 'db' or prop is None:
        return QueryAnalysis('parsed', False, limitations=('unsupported_collection_access',))
    collection = _key(prop)
    if collection is None or any(c.type == 'optional_chain' for c in node.children):
        return QueryAnalysis('parsed', False, limitations=('unsupported_collection_access',))
    # Restore source order after tracing the outermost call first.
    chain.reverse()
    api, args, call = chain[0]
    if api not in _APIS:
        return QueryAnalysis('parsed', False, collection, limitations=('unsupported_api',))
    commands = [Command(api, _span(call))]
    windows = []
    limitations = []
    arguments = _children(args)
    # Inspect literal stages only for aggregation pipelines, and literal query arguments for other APIs.
    if api == 'aggregate':
        if len(arguments) != 1 or arguments[0].type != 'array' or _has_hole(arguments[0]):
            limitations.append('requires_literal_pipeline')
        else:
            for stage in _children(arguments[0]):
                pairs = _pairs(stage)
                if pairs is None or len(pairs) != 1:
                    limitations.append('unsupported_stage_shape')
                    continue
                name, payload = pairs[0]
                commands.append(Command(name, _span(stage)))
                if name not in _STAGES or not _literal(payload):
                    limitations.append('unsupported_stage_or_argument')
                if name in ('$limit', '$skip'):
                    value = _integer(payload)
                    if value is None or value < (1 if name == '$limit' else 0):
                        limitations.append('unsupported_window_value')
                    else:
                        windows.append(Window(name, value, _span(stage)))
    else:
        max_args = 2 if api in ('find', 'findOne') else 1
        if len(arguments) > max_args or any(arg.type != 'object' or not _literal(arg) for arg in arguments):
            limitations.append('requires_literal_query_arguments')
    # Retain only the supported cursor chain methods, and validate their literal arguments.
    for method, args, call in chain[1:]:
        arguments = _children(args)
        if api != 'find' or method not in ('sort', 'skip', 'limit'):
            limitations.append('unsupported_cursor_chain')
            continue
        commands.append(Command(method, _span(call)))
        if len(arguments) != 1:
            limitations.append('unsupported_cursor_arguments')
        elif method == 'sort':
            if arguments[0].type != 'object' or not _literal(arguments[0]):
                limitations.append('requires_literal_sort')
        else:
            value = _integer(arguments[0])
            if value is None or value < 0:
                limitations.append('unsupported_window_value')
            else:
                windows.append(Window(method, value, _span(call)))
    return QueryAnalysis('parsed', not limitations, collection, api, tuple(commands),
                         tuple(windows), tuple(dict.fromkeys(limitations)))
