"""Translate a fully inspected find or aggregate into a ReadCommand with BSON arguments."""
import json
from dataclasses import dataclass
from pathlib import Path
import subprocess
from bson import json_util
from Comparator.parsing.queries import _STAGES, _children, _pairs, _text

READ_STAGES = frozenset(_STAGES)
LITERALS = Path(__file__).with_name("literals.cjs")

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

def decode_arguments(nodes):
    """Keep BSON document key order and delegate shell scalar conversion to the MongoDB parser."""
    leaves = []
    targets = []

    def collect(node, parent, key):
        """Build containers in source order and remember where each decoded scalar belongs."""
        if node.type == "object":
            parent[key] = {}
            for name, child in _pairs(node):
                collect(child, parent[key], name)
        elif node.type == "array":
            children = _children(node)
            parent[key] = [None] * len(children)
            for index, child in enumerate(children):
                collect(child, parent[key], index)
        else:
            constructor = None
            if node.type == "call_expression":
                constructor = _text(node.child_by_field_name("function"))
                node, = _children(node.child_by_field_name("arguments"))
            parent[key] = None
            leaves.append((constructor, _text(node)))
            targets.append((parent, key))

    arguments = [None] * len(nodes)
    for index, node in enumerate(nodes):
        collect(node, arguments, index)
    if leaves:
        process = subprocess.run(["node", str(LITERALS)], input=json.dumps(leaves),
                                 capture_output=True, text=True, timeout=5)
        if process.returncode:
            raise ValueError(f"MongoDB literal translation failed: {process.stderr.strip()}")
        for (parent, key), value in zip(targets, json.loads(process.stdout), strict=True):
            parent[key] = json_util.object_hook(value) if isinstance(value, dict) else value
    return arguments

def read_command(source, analysis):
    """Translate a fully inspected find or aggregate into a ReadCommand with BSON arguments."""
    if len(source.encode()) > 200_000 or not analysis.structural_complete or analysis.api not in {"find", "aggregate"}:
        raise ValueError("Live execution requires one fully inspected find or aggregate")
    if analysis.syntax_tree is None or analysis.source != source:
        raise ValueError("Live source differs from the inspected query")
    chain = analysis.argument_nodes
    values = iter(decode_arguments([node for _, args in chain for node in args]))
    base = [next(values) for _ in chain[0][1]]
    modifiers = tuple((method, next(values)) for method, _ in chain[1:])
    # promoteValues controls shell result decoding. The live driver already uses canonical EJSON.
    if analysis.api == "aggregate" and len(base) == 2 and base[1] == {"promoteValues": False}:
        base.pop()
    if analysis.api == "aggregate" and (len(base) != 1 or any(
            len(stage) != 1 or next(iter(stage)) not in READ_STAGES for stage in base[0])):
        raise ValueError("Unsupported live pipeline or options")
    return ReadCommand(analysis.collection, analysis.api, base, modifiers)
