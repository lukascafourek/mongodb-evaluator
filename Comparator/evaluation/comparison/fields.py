"""Field diagnostics inside documents paired by a visible identifier."""
from collections import Counter, defaultdict
import re
from Comparator.evaluation.comparison.matching import array_changes, signature
from Comparator.evaluation.model import Finding, UnsupportedCase
from Comparator.values import Kind
from Comparator.evaluation.contracts.configuration import ConfigurationError

_ORDERED = {"defaultOrder": "respect", "paths": {}}
_EJSON_TAGS = {Kind.INT64: "$numberLong", Kind.OBJECT_ID: "$oid", Kind.DECIMAL128: "$numberDecimal"}

def rows_by_id(rows):
    """Index rows by unique string identifiers suitable for diagnostic paths."""
    indexed = {}
    for row in rows:
        key = row.field("id")
        if key.kind != Kind.STRING or not re.fullmatch(r"[\w-]+", key.data) or key.data in indexed:
            raise UnsupportedCase("Array diagnostics require unique visible string identifiers")
        indexed[key.data] = row
    return indexed

def array_difference(field, ref, actual, arrays, key):
    """Classify a supported scalar-array mismatch under its path-specific policy."""
    if any(v.kind in {Kind.ARRAY, Kind.DOCUMENT} for v in (*ref.data, *actual.data)):
        raise UnsupportedCase("Changed array contains nested values")
    expected = Counter((v.kind, v.data) for v in ref.data)
    observed = Counter((v.kind, v.data) for v in actual.data)
    rule = arrays["paths"].get(field, {})
    order = rule.get("order", arrays["defaultOrder"])
    completeness = rule.get("completeness", arrays.get("defaultCompleteness", "exact"))
    if expected == observed and order == "respect":
        code = "ARRAY_ORDER_MISMATCH"
    elif expected < observed and order == "ignore":
        code = "EXTRA_ARRAY_ITEM"
    elif observed < expected and order == "ignore" and completeness == "exact":
        code = "NESTED_ARRAY_TRUNCATED"
    else:
        raise UnsupportedCase("Array differences require additional comparison rules")
    weight = rule.get("extraWeight") if code == "EXTRA_ARRAY_ITEM" else None
    return Finding(code, field, f"$[id={key}].{field}", weight_override=weight)

def changed_fields(ref, actual, path=()):
    """Yield changed field pairs in path order, keeping arrays as whole grading units."""
    if ref.kind == actual.kind == Kind.DOCUMENT:
        left, right = dict(ref.data), dict(actual.data)
        for name in sorted(left.keys() | right.keys()):
            before = left[name] if name in left else ref.field(name)
            after = right[name] if name in right else actual.field(name)
            yield from changed_fields(before, after, (*path, name))
    elif signature(ref, path, _ORDERED) != signature(actual, path, _ORDERED):
        yield path, ref, actual

def diagnostic_value(value):
    """Keep the original value for supported scalar types, or convert to a string for unsupported types."""
    if value.kind == Kind.DATE:
        return {"$date": {"$numberLong": str(value.data)}}
    if value.kind == Kind.STRING:
        return value.data
    return {_EJSON_TAGS[value.kind]: str(value.data)}

def field_differences(ref, actual, path, arrays, key, accepted_paths):
    """Classify one changed field under its configured array policy."""
    if any(not name.isidentifier() for name in path):
        raise UnsupportedCase("Field difference needs a quoted diagnostic path")
    if ref.kind == actual.kind == Kind.ARRAY and signature(ref, path, arrays) == signature(actual, path, arrays):
        accepted_paths.update(array_changes(ref, actual, path, arrays))
        return
    field = ".".join(path)
    location = f"$[id={key}].{field}"
    if ref.kind == Kind.MISSING:
        yield Finding("EXTRA_FIELD", field, location)
    elif actual.kind == Kind.MISSING:
        yield Finding("MISSING_FIELD", field, location)
    elif ref.kind == actual.kind == Kind.ARRAY:
        yield array_difference(field, ref, actual, arrays, key)
    elif ref.kind == actual.kind == Kind.INT32:
        yield Finding("WRONG_FIELD_VALUE", field, location, diagnostic_values=(ref.data, actual.data))
    elif (ref.kind == actual.kind == Kind.JSON_NUMBER and
          all(n == n.to_integral_value() for n in (ref.data, actual.data))):
        # Compare exact parsed integers. Bound optional JSON evidence before expanding decimal exponents.
        values = (ref.data, actual.data)
        evidence = tuple(map(int, values)) if all(-2**63 <= n < 2**63 for n in values) else None
        yield Finding("WRONG_FIELD_VALUE", field, location, diagnostic_values=evidence)
    elif (ref.supported and actual.supported and (ref.kind == actual.kind or Kind.STRING in (ref.kind, actual.kind))
          and all(v.kind in _EJSON_TAGS or v.kind in {Kind.STRING, Kind.DATE} for v in (ref, actual))):
        yield Finding("WRONG_FIELD_VALUE", field, location,
                      diagnostic_values=(diagnostic_value(ref), diagnostic_value(actual)))
    elif Kind.NULL in (ref.kind, actual.kind):
        yield Finding("WRONG_FIELD_VALUE", field, location)
    else:
        raise UnsupportedCase("Changed value requires additional comparison rules")

def relaxed_shape_change(path, ref, actual, projection):
    """Apply projection rules to a missing field or its parent, returning True if the difference is acceptable."""
    if Kind.MISSING not in (ref.kind, actual.kind):
        return False
    rules = projection["paths"]
    field = ".".join(path)
    if any(not name.isidentifier() for name in path):
        raise UnsupportedCase("Projection difference needs a quoted diagnostic path")
    if any(name.startswith(field + ".") for name in rules) or rules.get(field, {}).get("requiredFields"):
        raise UnsupportedCase("A missing parent requires descendant projection checks")
    parent = rules.get(".".join(path[:-1]), {})
    if actual.kind == Kind.MISSING and path[-1] in parent.get("requiredFields", ()):
        return False
    for end in range(len(path), 0, -1):
        rule = rules.get(".".join(path[:end]), {})
        if "mode" in rule:
            return rule["mode"] == "ignore"
    return projection["mode"] == "ignore"

def validate_required_fields(reference, rules):
    """Check that the reference can demonstrate every explicitly required field."""
    for parent, rule in rules.items():
        for name in rule.get("requiredFields", ()):
            path = (*parent.split("."), name)
            for row in reference:
                value = row
                for part in path:
                    if value.kind != Kind.DOCUMENT:
                        break
                    value = value.field(part)
                else:
                    if value.kind != Kind.MISSING:
                        continue
                field = ".".join(path)
                raise ConfigurationError(f"Reference result lacks required field '{field}'",
                                         code="INVALID_REFERENCE_OUTPUT", field=field)

def compare_keyed_rows(reference, student, arrays, projection=None):
    """Diagnose differing rows after matching their visible identifiers."""
    if projection:
        validate_required_fields(reference, projection["paths"])
    left = rows_by_id(reference)
    right = rows_by_id(student)
    if left.keys() != right.keys():
        raise UnsupportedCase("Result identifiers differ")
    findings = []
    if list(left) != list(right):
        findings.append(Finding("ACCEPTABLE_ORDER_DIFFERENCE"))
    accepted_paths = set()
    relaxed_fields = set()
    omissions = defaultdict(list)
    for key, row in left.items():
        for path, ref, actual in changed_fields(row, right[key]):
            if projection and relaxed_shape_change(path, ref, actual, projection):
                relaxed_fields.add(".".join(path))
                continue
            for finding in field_differences(ref, actual, path, arrays, key, accepted_paths):
                if finding.code == "MISSING_FIELD":
                    omissions[finding.field].append(finding)
                else:
                    findings.append(finding)
    for field, occurrences in omissions.items():
        if len(occurrences) == len(left) and len(left) > 1:
            findings.append(Finding("MISSING_FIELD", field, f"$[*].{field}", affected_ids=tuple(left)))
        else:
            findings.extend(occurrences)
    if relaxed_fields and not any(issue.code not in {"ACCEPTABLE_ORDER_DIFFERENCE"} for issue in findings):
        field = next(iter(relaxed_fields)) if len(relaxed_fields) == 1 else None
        findings.append(Finding("ACCEPTABLE_PROJECTION_DIFFERENCE", field))
    return findings + accepted_array_findings(accepted_paths)

def accepted_array_findings(paths):
    """Emit one informational issue per distinct reordered array path."""
    return [Finding("ACCEPTABLE_ARRAY_ORDER_DIFFERENCE", ".".join(path), "$." + ".".join(path))
            for path in sorted(paths)]
