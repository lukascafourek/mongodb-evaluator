"""Acorn-based query analysis for MongoDB shell expressions."""
from __future__ import annotations
from dataclasses import dataclass, field, replace
import json
import sys
from pathlib import Path
from subprocess import run
from types import MappingProxyType
if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from Comparator.parsing.ast_nodes import Span, field_pairs, freeze_node, integer, is_literal, is_string, span
from Comparator.parsing.mql import Command, MqlFacts, NESTED_OPERATORS, STAGES, SortSpec, Window, sort_spec

_BRIDGE = Path(__file__).with_name("parse_query.cjs")
_APIS = {'find', 'findOne', 'countDocuments', 'aggregate', 'distinct'}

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

    @property
    def final_single_limit(self) -> bool:
        """Whether the query ends with a single limit of 1, which is a common pattern for findOne."""
        if len(self.windows) != 1 or not self.commands:
            return False
        window, = self.windows
        return (window.name in {"limit", "$limit"} and window.value == 1
                and self.commands[-1].span == window.span)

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
        if name not in STAGES | _APIS | {"sort", "skip", "limit"}:
            return None
        return False if self.structural_complete else None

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
        response = json.loads(line, object_hook=freeze_node)
        if "error" in response:
            return QueryAnalysis("parse_error", False, error_spans=(Span(*response["error"]),), source=source)
        if "tree" in response:
            tree = response["tree"]
            return replace(_inspect(tree), syntax_tree=tree, source=source)
    except RecursionError:
        pass
    return QueryAnalysis("resource_limit", False, limitations=("analysis_depth_limit",), source=source)

def _inspect_arguments(api, arguments, facts):
    """Validate the base call and inspect its filters, projections or aggregation pipeline."""
    if api == 'aggregate':
        if len(arguments) == 2:
            options = field_pairs(arguments[1])
            if (options is None or len(options) != 1 or options[0][0] != 'promoteValues'
                    or options[0][1].get("value") is not False):
                facts.limitations.append('unsupported_aggregate_options')
        if len(arguments) not in (1, 2):
            facts.limitations.append('requires_literal_pipeline')
        else:
            facts.inspect(arguments[0], ())
    elif api == 'distinct':
        if (len(arguments) not in (1, 2) or not is_string(arguments[0])
                or (len(arguments) == 2 and (arguments[1]["type"] != "ObjectExpression"
                                             or not is_literal(arguments[1])))):
            facts.limitations.append('requires_literal_distinct_arguments')
    else:
        max_args = 2 if api in ('find', 'findOne') else 1
        if len(arguments) > max_args or any(arg["type"] != "ObjectExpression"
                                            or not is_literal(arg) for arg in arguments):
            facts.limitations.append('requires_literal_query_arguments')
    if api != "aggregate":
        query_args = arguments[1:] if api == "distinct" else arguments
        if query_args:
            facts.expressions(query_args[0], "filter")
        if len(query_args) > 1:
            # Find projections also allow special projection operators with their own grammar.
            facts.expressions(query_args[1], "fields")

def _inspect_cursor(api, modifiers, facts):
    """Record cursor operations in source order, keeping invalid arguments as limitations."""
    for method, arguments, call in modifiers:
        if api != 'find' or method not in ('sort', 'skip', 'limit'):
            facts.limitations.append('unsupported_cursor_chain')
            continue
        facts.commands.append(Command(method, span(call)))
        if method == 'sort':
            facts.sorts.append(sort_spec(method, arguments[0] if len(arguments) == 1 else None, call))
        if len(arguments) != 1:
            facts.limitations.append('unsupported_cursor_arguments')
        elif method == 'sort':
            if arguments[0]["type"] != "ObjectExpression" or not is_literal(arguments[0]):
                facts.limitations.append('requires_literal_sort')
        else:
            value = integer(arguments[0])
            if value is None or value < 0:
                facts.limitations.append('unsupported_window_value')
            else:
                facts.windows.append(Window(method, value, span(call)))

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
    facts = MqlFacts(commands=[Command(api, span(call))])
    _inspect_arguments(api, arguments, facts)
    _inspect_cursor(api, chain[1:], facts)
    return QueryAnalysis('parsed', not facts.limitations, collection, api, tuple(facts.commands),
                         tuple(facts.windows), tuple(dict.fromkeys(facts.limitations)), operators=tuple(facts.operators),
                         operators_complete=facts.operators_complete and not facts.limitations, sorts=tuple(facts.sorts),
                         argument_nodes=tuple((name, args) for name, args, _ in chain))

def resolve_literal_helper(query):
    """Expand one parameterless literal pipeline helper for translation, without inferring lineage."""
    tree = query.syntax_tree
    if tree is None or len(tree["body"]) != 2:
        return query
    fn, statement = tree["body"]
    if (fn["type"] != "FunctionDeclaration" or fn["params"] or fn["async"] or fn["generator"]
            or fn["id"]["name"] == "db" or statement["type"] != "ExpressionStatement"):
        return query
    body = fn["body"]["body"]
    if len(body) != 1 or body[0]["type"] != "ReturnStatement":
        return query
    result = body[0]["argument"]
    call = statement["expression"]
    if (not is_literal(result) or call["type"] != "CallExpression" or len(call["arguments"]) != 1
            or call["arguments"][0]["type"] != "ArrayExpression"):
        return query
    pipeline, = call["arguments"]
    elements = pipeline["elements"]
    if not elements or not elements[-1] or not all(is_literal(stage) for stage in elements[:-1]):
        return query
    spread = elements[-1]["type"] == "SpreadElement"
    invocation = elements[-1]["argument"] if spread else elements[-1]
    if (invocation["type"] != "CallExpression" or invocation["arguments"] or invocation["optional"]
            or invocation["callee"]["type"] != "Identifier" or invocation["callee"]["name"] != fn["id"]["name"]
            or result["type"] != ("ArrayExpression" if spread else "ObjectExpression")):
        return query
    stages = result["elements"] if spread else (result,)
    expanded = freeze_node({**pipeline, "elements": elements[:-1] + stages})
    expression = freeze_node({**call, "arguments": (expanded,)})
    inspected = _inspect({"body": ({**statement, "expression": expression},)})
    if inspected.api != "aggregate" or not inspected.structural_complete:
        return query
    return replace(inspected, syntax_tree=tree, source=query.source)
