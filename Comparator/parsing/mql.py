"""MQL pipeline and query analysis."""
from dataclasses import dataclass, field
import sys
from pathlib import Path
if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from Comparator.parsing.ast_nodes import Span, field_pairs, integer, is_literal, is_string, span
from Comparator.parsing.mql_expressions import NAMED_EXPRESSIONS, PIPELINE_STAGES, POSITIONAL_EXPRESSIONS

STAGES = {'$match', '$project', '$addFields', '$sort', '$skip',
           '$limit', '$group', '$unwind', '$set', '$count'} | PIPELINE_STAGES.keys()
NESTED_OPERATORS = frozenset({"$where", "$sum", "$function"})

@dataclass(frozen=True)
class Command:
    """A recognized query API call or aggregation stage."""
    name: str
    span: Span
    # From the root, each triple identifies the parent stage index, name and argument.
    pipeline_path: tuple[int | str, ...] = ()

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

def sort_spec(method, node, call):
    """Return a literal sort specification, or None if dynamic or invalid."""
    pairs = field_pairs(node) if node is not None else None
    fields = []
    for key, value in pairs or ():
        direction = integer(value)
        if direction not in (-1, 1):
            return SortSpec(method, None, span(call))
        fields.append((key, direction))
    return SortSpec(method, tuple(fields) if fields else None, span(call))

def _filter_operators(key, key_node, value, record):
    """Visit a filter operand for supported operators, and record their source spans."""
    if key == "$where":
        record(key, key_node)
        return True
    if key in {"$and", "$or", "$nor"}:
        return _operators(value, "filter", record)
    if key == "$expr":
        return _operators(value, "expression", record)
    if key.startswith("$"):
        return False
    if value["type"] != "ObjectExpression":
        return True
    complete = True
    for op, arg in field_pairs(value) or ():
        if op == "$elemMatch":
            complete &= _operators(arg, "filter", record)
        elif op.startswith("$") and op not in {"$eq", "$ne", "$in", "$nin", "$lt", "$lte", "$gt", "$gte",
                                               "$exists", "$regex", "$options", "$type", "$size"}:
            complete = False
    return complete

def _operators(node, context, record):
    """Inspect a literal object or array for supported operators, and record their source spans."""
    if node is None:
        return False
    if node["type"] == "ArrayExpression":
        complete = True
        for child in node["elements"]:
            complete &= _operators(child, context, record)
        return complete
    if node["type"] != "ObjectExpression":
        return is_literal(node)
    properties = node.get("_ordered_properties")
    if properties is None:
        return False
    complete = True
    for key, key_node, value in properties:
        if context == "filter":
            complete &= _filter_operators(key, key_node, value, record)
        elif context == "fields":
            complete &= _operators(value, "expression", record)
        elif key in {"$literal", "$const"}:
            continue
        elif key == "$function":
            record(key, key_node)
            for param, arg in field_pairs(value) or ():
                if param == "args":
                    complete &= _operators(arg, "expression", record)
        elif key == "$cond" and value["type"] == "ArrayExpression":
            # MongoDB also accepts the positional if/then/else form.
            complete &= _operators(value, "expression", record)
        elif key in NAMED_EXPRESSIONS:
            complete &= _named_operators(key, value, record)
        elif not key.startswith("$") or key in POSITIONAL_EXPRESSIONS or key == "$push":
            if key == "$sum":
                record(key, key_node)
            complete &= _operators(value, "expression", record)
        else:
            complete = False
    return complete

def _named_operators(operator, value, record):
    """Visit expression operands using the generated named-argument roles."""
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
            complete &= _operators(argument, role, record)
        elif role == "fields":
            complete &= argument["type"] == "ObjectExpression" and _operators(argument, role, record)
        elif role == "string":
            complete &= is_string(argument)
        # Sort keys and variable names contain no expression operands.
    return complete

@dataclass
class MqlFacts:
    """Collect stages in source order and keep result modifiers local to the outer pipeline."""
    commands: list = field(default_factory=list)
    operators: list = field(default_factory=list)
    windows: list = field(default_factory=list)
    sorts: list = field(default_factory=list)
    limitations: list = field(default_factory=list)
    operators_complete: bool = True

    def expressions(self, node, context, path=()):
        """Attach the enclosing pipeline location to each proven expression operator."""

        def record(name, key_node):
            """Record the operator at its source span in the current pipeline."""
            self.operators.append(Command(name, span(key_node), path))

        self.operators_complete &= _operators(node, context, record)

    def nested(self, name, payload, path):
        """Visit only operands declared as pipelines or expression maps by the stage grammar."""
        if name == "$unionWith" and is_string(payload):
            return True
        required, roles = PIPELINE_STAGES[name]
        pairs = field_pairs(payload)
        if pairs is None:
            return False
        names = {key for key, _ in pairs}
        valid = set(required) <= names
        if name == "$lookup":
            # Equality joins require both keys. Pipeline joins may also use that pair.
            valid &= (("localField" in names) == ("foreignField" in names)
                      and ("pipeline" in names or {"localField", "from"} <= names)
                      and ("let" not in names or "pipeline" in names))
        for key, arg in pairs:
            role = roles.get(key, roles.get("*"))
            if role == "pipeline":
                self.inspect(arg, (*path, key))
            elif role == "object" and arg["type"] == "ObjectExpression":
                self.expressions(arg, "fields", path[:-2])
            elif role != "string" or not is_string(arg):
                valid = False
        return valid

    def inspect(self, pipeline, path):
        """Walk one literal pipeline, retaining known stages even if a sibling is unsupported."""
        if pipeline["type"] != "ArrayExpression":
            self.limitations.append("requires_literal_pipeline")
            return
        for index, stage in enumerate(pipeline["elements"]):
            pairs = field_pairs(stage) if stage is not None else None
            if not pairs or len(pairs) != 1:
                self.limitations.append("unsupported_stage_shape")
                continue
            name, payload = pairs[0]
            self.commands.append(Command(name, span(stage), path))
            if name not in STAGES or not is_literal(payload):
                self.limitations.append("unsupported_stage_or_argument")
                continue
            if name in PIPELINE_STAGES:
                if not self.nested(name, payload, (*path, index, name)):
                    self.limitations.append("unsupported_stage_or_argument")
            elif name in {"$group", "$project", "$set", "$addFields", "$match"}:
                self.expressions(payload, "filter" if name == "$match" else "fields", path)
            elif name == "$sort" and not path:
                self.sorts.append(sort_spec(name, payload, stage))
            elif name in ("$skip", "$limit"):
                value = integer(payload)
                if value is None or value < (1 if name == "$limit" else 0):
                    self.limitations.append("unsupported_window_value")
                elif not path:
                    self.windows.append(Window(name, value, span(stage)))
