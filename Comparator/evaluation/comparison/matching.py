"""Typed occurrence keys and pairing under the task's array policy."""
from collections import Counter, defaultdict, deque
from Comparator.evaluation.model import UnsupportedCase
from Comparator.values import Kind

def signature(value, path, arrays):
    """Build a hashable key that preserves types and the configured array multiplicities."""
    if value.kind == Kind.DOCUMENT:
        fields = ((name, signature(child, (*path, name), arrays)) for name, child in value.data)
        return value.kind, frozenset(fields)
    if value.kind == Kind.ARRAY:
        items = tuple(signature(item, path, arrays) for item in value.data)
        rule = arrays["paths"].get(".".join(path), {})
        if rule.get("order", arrays["defaultOrder"]) == "ignore":
            return value.kind, frozenset(Counter(items).items())
        return value.kind, items
    return value.kind, value.data

def paired(left, right, keys_left, keys_right):
    """Pair matching keys in encounter order, consuming each occurrence once."""
    positions = defaultdict(deque)
    for index, key in enumerate(keys_right):
        positions[key].append(index)
    for value, key in zip(left, keys_left):
        yield value, right[positions[key].popleft()]

def array_changes(left, right, path, arrays):
    """Called only for values known to match under the active order policy."""
    if left.kind == Kind.DOCUMENT:
        other = dict(right.data)
        for field, value in left.data:
            yield from array_changes(value, other[field], (*path, field), arrays)
    elif left.kind == Kind.ARRAY:
        a = [signature(v, path, arrays) for v in left.data]
        b = [signature(v, path, arrays) for v in right.data]
        if a == b:
            matches = zip(left.data, right.data)
        else:
            yield path
            matches = paired(left.data, right.data, a, b)
        for ref, student in matches:
            yield from array_changes(ref, student, path, arrays)

def visible_keys(rows, fields):
    """Build an unambiguous identity from the scalar fields visible on both sides."""
    keys = []
    for row in rows:
        if not all(path in row for path in fields):
            raise UnsupportedCase("A common projection field is missing on some rows")
        values = [row[path] for path in fields]
        if any(not v.supported or v.kind in {Kind.ARRAY, Kind.DOCUMENT, Kind.NULL, Kind.MISSING} for v in values):
            raise UnsupportedCase("Projection matching requires comparable visible scalar fields")
        keys.append(tuple((v.kind, v.data) for v in values))
    if len(set(keys)) != len(keys):
        raise UnsupportedCase("Visible projection does not distinguish row occurrences")
    return keys
