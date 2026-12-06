"""Classify and report array differences."""
from collections import Counter
from Comparator.evaluation.comparison.matching import array_changes, signature
from Comparator.evaluation.model import Finding, UnsupportedCase

def compare_array(path, ref, actual, arrays, location, accepted_paths):
    """Collect findings for array differences between two objects."""
    if signature(ref, path, arrays) == signature(actual, path, arrays):
        accepted_paths.update(array_changes(ref, actual, path, arrays))
        return
    field = ".".join(path)
    expected = Counter(signature(v, path, arrays) for v in ref.data)
    observed = Counter(signature(v, path, arrays) for v in actual.data)
    rule = arrays["paths"].get(field, {})
    order = rule.get("order", arrays["defaultOrder"])
    completeness = rule.get("completeness", arrays.get("defaultCompleteness", "exact"))
    if expected == observed and order == "respect":
        code = "ARRAY_ORDER_MISMATCH"
    elif expected < observed and order == "ignore":
        code = "EXTRA_ARRAY_ITEM"
    elif observed < expected and order == "ignore" and completeness in {"exact", "allowSubsetAsPartial"}:
        code = "NESTED_ARRAY_TRUNCATED"
    else:
        raise UnsupportedCase("Array differences require additional comparison rules")
    weight = rule.get("extraWeight") if code == "EXTRA_ARRAY_ITEM" else None
    if code == "NESTED_ARRAY_TRUNCATED" and completeness == "allowSubsetAsPartial":
        weight = rule.get("subsetWeight")
    yield Finding(code, field, location, weight_override=weight)

def accepted_array_findings(paths):
    """Emit findings for array differences that are acceptable based on the comparison rules."""
    return [Finding("ACCEPTABLE_ARRAY_ORDER_DIFFERENCE", ".".join(path), "$." + ".".join(path))
            for path in sorted(paths)]
