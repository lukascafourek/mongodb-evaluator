"""Field diagnostics inside documents paired by a visible identifier."""
from collections import defaultdict
from decimal import Decimal, DecimalException, Inexact, localcontext
from math import isclose, isfinite
import re
from Comparator.evaluation.comparison.arrays import accepted_array_findings, compare_array
from Comparator.evaluation.comparison.matching import ordered_signature
from Comparator.evaluation.model import Finding, UnsupportedCase
from Comparator.values import Kind
from Comparator.evaluation.contracts.configuration import ConfigurationError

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

def changed_fields(ref, actual, path=()):
    """Yield changed field pairs in path order, keeping arrays as whole grading units."""
    if ref.kind == actual.kind == Kind.DOCUMENT:
        left, right = dict(ref.data), dict(actual.data)
        for name in sorted(left.keys() | right.keys()):
            before = left[name] if name in left else ref.field(name)
            after = right[name] if name in right else actual.field(name)
            yield from changed_fields(before, after, (*path, name))
    elif ordered_signature(ref) != ordered_signature(actual):
        yield path, ref, actual

def diagnostic_value(value):
    """Keep the original value for supported scalar types, or convert to a string for unsupported types."""
    if value.kind == Kind.DATE:
        return {"$date": {"$numberLong": str(value.data)}}
    if value.kind == Kind.STRING:
        return value.data
    return {_EJSON_TAGS[value.kind]: str(value.data)}

def _json_number(value):
    """Return a JSON number if the value can be represented without losing precision, otherwise None."""
    if isinstance(value, Decimal):
        if value == value.to_integral_value() and -2**63 <= value < 2**63:
            return int(value)
        number = float(value)
        return number if isfinite(number) and Decimal(str(number)) == value else None
    return value

def numeric_evidence(expected, actual):
    """Include the original numeric values if they can be represented as JSON numbers, otherwise None."""
    pair = _json_number(expected.data), _json_number(actual.data)
    return pair if None not in pair else None

def computed_difference(ref, actual, rule, field, location):
    """Compare two computed values, yielding a single finding if they differ beyond the configured tolerance."""
    if ref.kind != actual.kind or ref.kind not in {Kind.JSON_NUMBER, Kind.INT32, Kind.INT64, Kind.DOUBLE}:
        raise UnsupportedCase("Computed field requires comparable numeric values")
    if not ref.supported or not actual.supported:
        raise UnsupportedCase("Non-finite computed value")
    if rule.get("dataType") == "int":
        if ref.kind == Kind.DOUBLE or (ref.kind == Kind.JSON_NUMBER
                                       and any(n != n.to_integral_value() for n in (ref.data, actual.data))):
            raise UnsupportedCase("Integer metrics require integral values")
    tolerance = rule.get("numericTolerance", 0) if rule.get("role") == "avg" else 0
    if ref.data == actual.data:
        return
    if tolerance and ref.kind in {Kind.DOUBLE, Kind.JSON_NUMBER}:
        if ref.kind == Kind.DOUBLE:
            within = isclose(ref.data, actual.data, abs_tol=tolerance, rel_tol=0)
        else:
            # Do not let decimal context rounding turn an outside value into a boundary match.
            try:
                with localcontext() as context:
                    context.prec = max(context.prec, len(ref.data.as_tuple().digits),
                                       len(actual.data.as_tuple().digits)) + 1
                    context.traps[Inexact] = True
                    within = abs(ref.data - actual.data) <= Decimal(str(tolerance))
            except DecimalException as exc:
                raise UnsupportedCase("Cannot establish the exact numeric difference") from exc
        if within:
            return
    yield Finding("WRONG_COMPUTED_VALUE", field, location, diagnostic_values=numeric_evidence(ref, actual))

def field_differences(ref, actual, path, arrays, root, accepted_paths, double):
    """Classify one changed field under its configured array policy."""
    if any(not name.isidentifier() for name in path):
        raise UnsupportedCase("Field difference needs a quoted diagnostic path")
    field = ".".join(path)
    location = f"{root}.{field}"
    if ref.kind == actual.kind == Kind.DOUBLE and ref.supported and actual.supported:
        if not isclose(ref.data, actual.data, abs_tol=double.get("absoluteTolerance", 0),
                       rel_tol=double.get("relativeTolerance", 0)):
            yield Finding("WRONG_FIELD_VALUE", field, location)
    elif ref.kind == actual.kind == Kind.JSON_NUMBER and any(double.values()):
        raise UnsupportedCase("Double tolerance requires numeric type evidence")
    elif ref.kind == Kind.MISSING:
        yield Finding("EXTRA_FIELD", field, location)
    elif actual.kind == Kind.MISSING:
        yield Finding("MISSING_FIELD", field, location)
    elif ref.kind == actual.kind == Kind.ARRAY:
        yield from compare_array(path, ref, actual, arrays, location, accepted_paths)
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

def compare_single_document(reference, student, arrays):
    """Compare two documents, returning a list of findings for each changed field."""
    findings = []
    accepted_paths = set()
    for path, ref, actual in changed_fields(reference, student):
        findings.extend(field_differences(ref, actual, path, arrays, "$", accepted_paths, {}))
    return findings + accepted_array_findings(accepted_paths)

def compare_keyed_rows(reference, student, arrays, projection=None, computed=None, double=None):
    """Diagnose differing rows after matching their visible identifiers."""
    computed = computed or {}
    double = double or {}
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
        student_row = right[key]
        root = f"$[id={key}]"
        for name, rule in computed.items():
            findings.extend(computed_difference(row.field(name), student_row.field(name), rule, name, f"{root}.{name}"))
        for path, ref, actual in changed_fields(row, student_row):
            if path[0] in computed:
                continue
            if projection and relaxed_shape_change(path, ref, actual, projection):
                relaxed_fields.add(".".join(path))
                continue
            for finding in field_differences(ref, actual, path, arrays, root, accepted_paths, double):
                if finding.code == "MISSING_FIELD":
                    omissions[finding.field].append(finding)
                else:
                    findings.append(finding)
    for field, occurrences in omissions.items():
        if len(occurrences) == len(left) and len(left) > 1:
            findings.append(Finding("MISSING_FIELD", field, f"$[*].{field}", affected_ids=tuple(left)))
        else:
            findings.extend(occurrences)
    if relaxed_fields and all(issue.code == "ACCEPTABLE_ORDER_DIFFERENCE" for issue in findings):
        field = next(iter(relaxed_fields)) if len(relaxed_fields) == 1 else None
        findings.append(Finding("ACCEPTABLE_PROJECTION_DIFFERENCE", field))
    if any(issue.code == "ARRAY_ORDER_MISMATCH" for issue in findings):
        return findings
    return findings + accepted_array_findings(accepted_paths)
