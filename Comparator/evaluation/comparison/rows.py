"""Compare whole row occurrences, projection and result order."""
from collections import Counter
from dataclasses import replace
from Comparator.evaluation.comparison.fields import accepted_array_findings, compare_keyed_rows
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

def compare_visible_rows(reference, student):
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
    expected = visible_keys(reference, fields)
    actual = visible_keys(student, fields)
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
    if left != right:
        findings.append(Finding("ACCEPTABLE_PROJECTION_DIFFERENCE"))
    if expected != actual:
        findings.append(Finding("ACCEPTABLE_ORDER_DIFFERENCE"))
    return findings
