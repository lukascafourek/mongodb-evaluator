"""Compare whole row occurrences, projection and result order."""
from collections import Counter
from dataclasses import replace
from Comparator.evaluation.comparison.arrays import accepted_array_findings, compare_array
from Comparator.evaluation.comparison.fields import compare_keyed_rows, numeric_evidence
from Comparator.evaluation.comparison.matching import array_changes, index_visible, ordered_signature, paired, signature
from Comparator.evaluation.model import Finding, UnsupportedCase
from Comparator.values import Kind

def without_fields(rows, names):
    """Copy each document with the named top-level fields omitted."""
    return [replace(row, data=tuple((k, v) for k, v in row.data if k not in names))
            for row in rows]

def missing_columns(reference, missing):
    """Report the missing top-level fields that are uniform or complementary across the reference rows."""
    uniform = {name for name in missing if all(row.field(name).kind != Kind.MISSING for row in reference)}
    for name in sorted(uniform):
        if not name.isidentifier():
            raise UnsupportedCase("Missing field needs a quoted diagnostic path")
        yield name, f"$[*].{name}"
    variants = missing - uniform
    if not variants:
        return
    values = [[value for key, value in row.data if key in variants] for row in reference]
    if (len(variants) != 2 or any(len(row) != 1 or row[0].kind != Kind.STRING for row in values)
            or any(not name.replace(" ", "_").isidentifier() for name in variants)):
        raise UnsupportedCase("Missing fields do not form complementary string columns")
    names = sorted(variants, key=lambda name: (not name.isidentifier(), name))
    paths = [f"$[*].{name}" if name.isidentifier() else f"$[*]['{name}']" for name in names]
    yield " / ".join(names), " or ".join(paths)

def compare(reference, student, arrays):
    """Compare row occurrences and report supported projection, value and order differences."""
    if len(student) < len(reference):
        # Establish a strict subset of whole rows before attributing the count
        # difference. Other value or array changes need separate diagnostics.
        available = Counter(map(ordered_signature, reference))
        returned = Counter(map(ordered_signature, student))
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
            columns = list(missing_columns(reference, missing))
            reference = without_fields(reference, missing)
            ids = tuple(value.data for row in reference if (value := row.field("id")).kind == Kind.STRING)
            affected = ids if len(set(ids)) == len(reference) else ()
            for name, path in columns:
                findings.append(Finding("MISSING_FIELD", name, path, affected_ids=affected))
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

def _array_fields(fields, reference, student):
    """Separate the shared paths that are arrays in every row from the scalar identity fields."""
    for path in fields:
        kinds = {row[path].kind if path in row else Kind.MISSING for side in (reference, student) for row in side}
        if Kind.ARRAY in kinds:
            if kinds != {Kind.ARRAY} or any(not part.isidentifier() for part in path):
                raise UnsupportedCase("Shared array paths must be unambiguous and present in every row")
            yield path

def _membership_difference(expected, actual):
    """Classify the difference between two sets of row identities as missing or extra."""
    if expected < actual:
        return Finding("EXTRA_DOCUMENT", expected_count=len(expected), actual_count=len(actual))
    if len(expected) != len(actual):
        raise UnsupportedCase("Different row counts with missing or changed identities")
    # Each common column must be disjoint before attributing the difference to selection.
    reference_columns = zip(*expected, strict=True)
    student_columns = zip(*actual, strict=True)
    for ref, stud in zip(reference_columns, student_columns, strict=True):
        if not set(ref).isdisjoint(stud):
            raise UnsupportedCase("Common fields only partially identify the differing rows")
    return Finding("WRONG_DOCUMENT_SET")

def compare_visible_rows(reference, student, arrays=None):
    """Compare the visible scalar fields of each row and report differences in membership or order."""
    if not reference or not student:
        raise UnsupportedCase("Empty results require separate membership diagnostics")
    reference = [dict(visible_leaves(row)) for row in reference]
    student = [dict(visible_leaves(row)) for row in student]
    left = {path for row in reference for path in row}
    right = {path for row in student for path in row}
    fields = left & right
    if not fields:
        if len(reference) == len(student):
            return [Finding("NO_COMMON_VISIBLE_FIELDS")]
        raise UnsupportedCase("Different row counts without shared identity")
    array_fields = sorted(_array_fields(fields, reference, student)) if arrays else []
    identity = sorted(fields.difference(array_fields))
    if not identity:
        raise UnsupportedCase("Array comparison requires a shared scalar identity")
    expected = index_visible(reference, identity)
    actual = index_visible(student, identity)
    if expected.keys() != actual.keys():
        if array_fields:
            raise UnsupportedCase("Array differences require matching row identities")
        return [_membership_difference(expected.keys(), actual.keys())]
    findings = []
    if array_fields:
        accepted_paths = set()
        for key, row in expected.items():
            for path in array_fields:
                findings.extend(compare_array(path, row[path], actual[key][path],
                                              arrays, ".".join(path), accepted_paths))
        findings.extend(accepted_array_findings(accepted_paths))
    if left != right:
        findings.append(Finding("ACCEPTABLE_PROJECTION_DIFFERENCE"))
    if list(expected) != list(actual):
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
    return [Finding("WRONG_SINGLE_METRIC", diagnostic_values=numeric_evidence(expected, actual))]
