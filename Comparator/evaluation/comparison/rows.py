"""Compare whole row occurrences, projection and result order."""
from collections import Counter
from dataclasses import replace
from Comparator.evaluation.comparison.fields import accepted_array_findings, array_difference, compare_keyed_rows, computed_difference, numeric_evidence
from Comparator.evaluation.comparison.matching import array_changes, paired, signature
from Comparator.evaluation.model import Finding, UnsupportedCase
from Comparator.values import Kind

def without_fields(rows, names):
    """Copy each document with the named top-level fields omitted."""
    return [replace(row, data=tuple((k, v) for k, v in row.data if k not in names))
            for row in rows]

def compare(reference, student, arrays):
    """Compare row occurrences and report supported projection, value and order differences."""
    if len(student) < len(reference):
        # Establish a strict subset of whole rows before attributing the count
        # difference. Other value or array changes need separate diagnostics.
        ordered = {"defaultOrder": "respect", "paths": {}}
        available = Counter(signature(row, (), ordered) for row in reference)
        returned = Counter(signature(row, (), ordered) for row in student)
        if returned <= available:
            return [Finding("MISSING_DOCUMENT", expected_count=len(reference), actual_count=len(student))]
        raise UnsupportedCase("Shorter result also contains changed or unexpected rows")
    findings = []
    missing = set()
    if reference and student and len(reference) == len(student):
        ref_names = {k for row in reference for k, _ in row.data}
        stud_names = {k for row in student for k, _ in row.data}
        extra = stud_names - ref_names
        for name in sorted(extra):
            if not name.isidentifier() or any(row.field(name).kind == Kind.MISSING for row in student):
                raise UnsupportedCase("Extra field requires a uniform top-level diagnostic path")
            findings.append(Finding("EXTRA_FIELD", name, f"$[*].{name}"))
        if extra:
            student = without_fields(student, extra)
        missing = ref_names - stud_names
        if missing:
            # The wildcard diagnostic requires a uniformly missing field.
            # Remaining visible values must identify each reference occurrence.
            if any(row.field(k).kind == Kind.MISSING for row in reference for k in missing):
                raise UnsupportedCase("Field missing on only some reference rows")
            reference = without_fields(reference, missing)
            ids = tuple(row.field("id").data for row in reference if row.field("id").kind == Kind.STRING)
            affected = ids if len(set(ids)) == len(reference) else ()
            for name in sorted(missing):
                if not name.isidentifier():
                    raise UnsupportedCase("Missing field needs a quoted diagnostic path")
                findings.append(Finding("MISSING_FIELD", name, f"$[*].{name}", affected_ids=affected))
    a = [signature(row, (), arrays) for row in reference]
    if missing and (any(not row.data for row in reference) or len(set(a)) != len(a)):
        raise UnsupportedCase("Remaining visible fields do not identify the rows")
    b = [signature(row, (), arrays) for row in student]
    # Fall back to visible IDs only when whole-row occurrence matching cannot explain the difference.
    if Counter(a) != Counter(b):
        return findings + compare_keyed_rows(reference, student, arrays)
    if a != b:
        findings.append(Finding("ACCEPTABLE_ORDER_DIFFERENCE"))
    paths = set()
    for ref, actual in paired(reference, student, a, b):
        paths.update(array_changes(ref, actual, (), arrays))
    return findings + accepted_array_findings(paths)

def visible_leaves(document, prefix=()):
    """Keep only the scalar fields visible on both sides of a comparison, recursively descending into documents."""
    for name, value in document.data:
        path = (*prefix, name)
        if value.kind == Kind.DOCUMENT and value.data:
            yield from visible_leaves(value, path)
        else:
            yield path, value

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

def compare_group_values(reference, student, computed, arrays):
    """Match each group of rows by the visible fields and compare the computed metrics within each group."""
    if not reference or not student:
        raise UnsupportedCase("Missing groups require separate membership diagnostics")
    names = {name for name, _ in reference[0].data}
    labels = sorted(names - computed.keys())
    if not labels or not computed.keys() <= names:
        raise UnsupportedCase("Grouped results need visible labels and declared metrics")

    def index(rows):
        """Build a mapping from the visible group key to the corresponding row data."""
        documents = [dict(row.data) for row in rows]
        if any(document.keys() != names for document in documents):
            raise UnsupportedCase("Missing or renamed group fields require separate diagnostics")
        return dict(zip(visible_keys(documents, labels), documents))

    left, right = index(reference), index(student)
    if left.keys() != right.keys():
        raise UnsupportedCase("Group membership differs")
    findings = [] if list(left) == list(right) else [Finding("ACCEPTABLE_ORDER_DIFFERENCE")]
    accepted_paths = set()
    for key, row in left.items():
        selector = ", ".join(f"{name}={row[name].data!r}" for name in labels)
        for name, rule in computed.items():
            ref, actual = row[name], right[key][name]
            location = f"$[{selector}].{name}"
            if rule["role"] in {"avg", "count"}:
                findings.extend(computed_difference(ref, actual, rule, name, location))
                continue
            if ref.kind != Kind.ARRAY or actual.kind != Kind.ARRAY:
                raise UnsupportedCase("Grouped array output requires two arrays")
            path = (name,)
            if signature(ref, path, arrays) == signature(actual, path, arrays):
                accepted_paths.update(array_changes(ref, actual, path, arrays))
            else:
                findings.append(array_difference(path, ref, actual, arrays, location))
    return findings + accepted_array_findings(accepted_paths)

def check_count_order(rows, order):
    """Check that the rows are sorted by the count of a single field, if requested by the task."""
    sort_field, = order["fields"]
    counts = [row.field(sort_field["field"]) for row in rows]
    for value in counts:
        if value.kind in {Kind.INT32, Kind.INT64}:
            continue
        if value.kind != Kind.JSON_NUMBER or value.data != value.data.to_integral_value():
            raise UnsupportedCase("Sorting by count requires integral values")
    values = [value.data for value in counts]
    if values != sorted(values, reverse=sort_field["direction"] == -1):
        raise UnsupportedCase("Required count order is violated")

def compare_group_membership(reference, student, computed):
    """Check that the groups of rows are disjoint and report a membership difference if they are not."""
    if not reference or not student:
        raise UnsupportedCase("Missing group results require separate diagnostics")
    names = {name for name, _ in reference[0].data}
    keys = names - computed
    if len(keys) != 1 or not computed <= names:
        raise UnsupportedCase("Grouped results need an unambiguous visible group key")
    field, = keys

    def group_keys(rows):
        """Return the set of visible group keys for the given rows, or raise an error if the rows are not uniform."""
        if any({name for name, _ in row.data} != names for row in rows):
            raise UnsupportedCase("Grouped result fields differ")
        return set(visible_keys([dict(row.data) for row in rows], [field]))

    if group_keys(reference).isdisjoint(group_keys(student)):
        return [Finding("WRONG_DOCUMENT_SET")]
    raise UnsupportedCase("Overlapping groups require per-group metric comparison")

def compare_visible_rows(reference, student, arrays=None):
    """Compare the visible scalar fields of each row and report differences in membership or order."""
    if not reference or not student:
        raise UnsupportedCase("Empty results require separate membership diagnostics")
    reference = [dict(visible_leaves(row)) for row in reference]
    student = [dict(visible_leaves(row)) for row in student]
    left = {path for row in reference for path in row}
    right = {path for row in student for path in row}
    fields = sorted(left & right)
    if not fields:
        if len(reference) == len(student):
            return [Finding("NO_COMMON_VISIBLE_FIELDS")]
        raise UnsupportedCase("Different row counts without shared identity")
    array_fields = []
    if arrays:
        for path in fields:
            kinds = {row[path].kind if path in row else Kind.MISSING for side in (reference, student) for row in side}
            if Kind.ARRAY in kinds:
                if kinds != {Kind.ARRAY} or any(not part.isidentifier() for part in path):
                    raise UnsupportedCase("Shared array paths must be unambiguous and present in every row")
                array_fields.append(path)
    if array_fields:
        fields = sorted(set(fields) - set(array_fields))
        if not fields:
            raise UnsupportedCase("Array comparison requires a shared scalar identity")
    expected = visible_keys(reference, fields)
    actual = visible_keys(student, fields)
    if array_fields and set(expected) != set(actual):
        raise UnsupportedCase("Array differences require matching row identities")
    if len(expected) != len(actual):
        if set(expected) < set(actual):
            return [Finding("EXTRA_DOCUMENT", expected_count=len(expected), actual_count=len(actual))]
        raise UnsupportedCase("Different row counts with missing or changed identities")
    if set(expected) != set(actual):
        # A shared projection field is not sufficient to identify the differing rows.
        # Report a membership difference only when every shared column is disjoint.
        if any(set(a) & set(b) for a, b in zip(zip(*expected), zip(*actual))):
            raise UnsupportedCase("Common fields only partially identify the differing rows")
        return [Finding("WRONG_DOCUMENT_SET")]
    findings = []
    if array_fields:
        by_key = dict(zip(actual, student))
        accepted_paths = set()
        for key, row in zip(expected, reference):
            for path in array_fields:
                ref, observed = row[path], by_key[key][path]
                if signature(ref, path, arrays) == signature(observed, path, arrays):
                    accepted_paths.update(array_changes(ref, observed, path, arrays))
                else:
                    findings.append(array_difference(path, ref, observed, arrays, ".".join(path)))
        findings.extend(accepted_array_findings(accepted_paths))
    if left != right:
        findings.append(Finding("ACCEPTABLE_PROJECTION_DIFFERENCE"))
    if expected != actual:
        findings.append(Finding("ACCEPTABLE_ORDER_DIFFERENCE"))
    return findings

def compare_scalar_result(reference, student, scalar_policy):
    """Compare a numeric metric and unwrap only the document shapes allowed by the task."""
    if reference.shape != "scalar":
        return [Finding("RESULT_SHAPE_MISMATCH")]
    shape_settings = {"document": "acceptSingleNumericFieldDocument",
                      "rows": "acceptSingleElementArrayWithNumericField"}
    actual = student.scalar
    if student.shape in shape_settings and scalar_policy[shape_settings[student.shape]]:
        if len(student.occurrences) == 1 and len(student.occurrences[0].data) == 1:
            _, actual = student.occurrences[0].data[0]
    numeric = {Kind.JSON_NUMBER, Kind.INT32, Kind.INT64, Kind.DOUBLE, Kind.DECIMAL128}
    expected = reference.scalar
    if expected.kind not in numeric or not expected.supported:
        raise UnsupportedCase("Reference metric requires a finite number")
    if actual is None or actual.kind not in numeric:
        return [Finding("RESULT_SHAPE_MISMATCH")]
    if not actual.supported:
        raise UnsupportedCase("Non-finite scalar metric")
    if expected.data == actual.data:
        return []
    evidence = tuple(numeric_evidence(value.data) for value in (expected, actual))
    return [Finding("WRONG_SINGLE_METRIC", diagnostic_values=evidence if None not in evidence else None)]
