"""Grade terminal aggregate windows using the original results and their ordered source."""
from dataclasses import dataclass
from Comparator.evaluation.comparison.matching import signature
from Comparator.evaluation.model import Finding, UnsupportedCase
from Comparator.values import Kind

@dataclass(frozen=True)
class WindowFacts:
    """Describe the pipeline prefix, sort keys and terminal skip and limit."""
    collection: str
    source: bytes
    sort: tuple
    skip: int
    limit: int | None

    def select(self, rows):
        """Apply the window to the given ordered rows, returning the slice that would be returned by the pipeline."""
        stop = None if self.limit is None else self.skip + self.limit
        return rows[self.skip:stop]

def compare_window(config, reference, student, ref_rows, stud_rows, full):
    """Attribute a changed window to the original evidence, or raise UnsupportedCase if not possible."""
    window = config["window"]
    if (reference.collection != student.collection or reference.source != student.source
            or ref_rows.shape != "rows" or stud_rows.shape != "rows"):
        raise UnsupportedCase("Window attribution requires comparable ordered sources")
    if (reference.skip, reference.limit) != (window["skip"] or 0, window["limit"]):
        raise UnsupportedCase("Reference window differs from the required settings")
    order = config["order"]
    if order["mode"] == "byFields":
        required = tuple((item["field"], item["direction"]) for item in order["fields"])
        if reference.sort[:len(required)] != required:
            raise UnsupportedCase("Reference sort differs from the required fields")
        if full is None:
            raise UnsupportedCase("Field-based windows require full reference evidence")
        field, direction = required[0]
        values = [row.field(field) for row in full.occurrences]
        numeric = {Kind.JSON_NUMBER, Kind.INT32, Kind.INT64, Kind.DOUBLE}
        if (any(not value.supported or value.kind not in numeric for value in values)
                or len({value.kind for value in values}) > 1):
            raise UnsupportedCase("Field-based windows require comparable numeric sort keys")
        keys_in_order = [value.data for value in values]
        if keys_in_order != sorted(keys_in_order, reverse=direction < 0):
            raise UnsupportedCase("Full reference evidence violates the required sort")
        if len(set(keys_in_order)) != len(keys_in_order):
            raise UnsupportedCase("Tied window boundaries require separate evidence")

    def keys(result):
        """Build a list of signatures for the given rows, using the configured arrays as context."""
        return [signature(row, (), config["arrays"]) for row in result.occurrences]

    expected, actual = keys(ref_rows), keys(stud_rows)
    if full is not None:
        source = keys(full)
        if reference.select(source) != expected:
            raise UnsupportedCase("Full reference evidence disagrees with the original window")
    elif reference.sort == student.sort and student.skip == 0 and student.limit is None:
        # The inspected student pipeline is the complete, ordered reference prefix.
        source = actual
        if reference.select(source) != expected:
            raise UnsupportedCase("Unwindowed student result disagrees with the reference slice")
    else:
        source = None
    if reference.sort != student.sort:
        if (order["mode"] == "matchReferenceOrder" and reference.limit == student.limit == 1
                and reference.skip == student.skip and len(expected) == len(actual) == 1 and actual != expected):
            return [Finding("WRONG_DOCUMENT_SET")]
        raise UnsupportedCase("Different sort keys require a separate ordering or boundary-tie check")
    # A changed bound is evidence only if applying it reproduces the actual rows.
    if source is not None and student.select(source) != actual:
        raise UnsupportedCase("Student output differs from the slice explained by its window")
    if (reference.skip, reference.limit) == (student.skip, student.limit) and expected == actual:
        return []
    if source is None or expected == actual:
        raise UnsupportedCase("Insufficient evidence to attribute a changed window")
    if reference.skip != student.skip and reference.limit == student.limit:
        return [Finding("WRONG_SKIP_VALUE", diagnostic_values=(reference.skip, student.skip))]
    if reference.skip == student.skip and reference.limit is not None:
        if student.limit is None:
            return [Finding("MISSING_REQUIRED_LIMIT", expected_limit=reference.limit, actual_count=len(actual))]
        return [Finding("WRONG_LIMIT_VALUE", diagnostic_values=(reference.limit, student.limit))]
    raise UnsupportedCase("Multiple window changes require separate diagnostics")
