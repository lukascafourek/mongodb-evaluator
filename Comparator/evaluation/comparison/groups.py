"""Match grouped results by visible labels before comparing order and declared metrics."""
from Comparator.evaluation.comparison.arrays import accepted_array_findings, compare_array
from Comparator.evaluation.comparison.fields import computed_difference
from Comparator.evaluation.comparison.matching import index_visible
from Comparator.evaluation.model import Finding, UnsupportedCase
from Comparator.values import Kind

def metric_aliases(left, right, computed, candidates):
    """Match computed fields to student group fields by value agreement across all groups."""
    aliases = {}
    columns = next(iter(right.values()))
    for name in computed:
        if name in columns:
            continue
        matches = []
        for candidate in candidates:
            try:
                agrees = all(not any(computed_difference(
                    row[name], right[key][candidate], computed[name], name, name))
                             for key, row in left.items())
            except UnsupportedCase:
                agrees = False
            if agrees:
                matches.append(candidate)
        if len(matches) != 1 or matches[0] in aliases.values():
            raise UnsupportedCase("Cannot establish a unique computed field alias")
        aliases[name] = matches[0]
    if set(aliases.values()) != candidates:
        raise UnsupportedCase("Unmatched student group fields")
    return aliases

def alias_findings(aliases, computed):
    """Apply the computed field aliasing rules to the matched fields and report any violations."""
    accepted = []
    for name, alias in aliases.items():
        rule = computed[name]
        allowed = rule.get("allowedAliases", ())
        if rule.get("allowDifferentName", True) and (not allowed or alias in allowed):
            accepted.append(name)
        else:
            yield Finding("UNALLOWED_COMPUTED_FIELD_ALIAS", field=name)
    if accepted:
        yield Finding("FIELD_NAME_MISMATCH_ACCEPTED", fields=tuple(accepted),
                      field=accepted[0] if len(accepted) == 1 else None)

def _index_groups(rows, columns, labels):
    """Require that all rows have the same group fields and index them by visible labels."""
    documents = [dict(row.data) for row in rows]
    if any(document.keys() != columns for document in documents):
        raise UnsupportedCase("Inconsistent group fields")
    return index_visible(documents, labels)

def compare_group_values(reference, student, computed, arrays, *, reference_order=False,
                         allow_aliases=False, ignore_projection=False, limited=False):
    """Match grouped results by visible labels before comparing order and declared metrics."""
    if not reference or not student:
        raise UnsupportedCase("Missing groups require separate membership diagnostics")
    names = {name for name, _ in reference[0].data}
    actual_names = {name for name, _ in student[0].data}
    reference_labels = names - computed.keys()
    labels = sorted(reference_labels & actual_names)
    # A single count has no grouping label, but there is only one possible pairing.
    singleton = (len(reference) == len(student) == 1 and not reference_labels
                 and all(rule.get("dataType") == "int" for rule in computed.values()))
    if (not labels and not singleton) or not computed.keys() <= names:
        raise UnsupportedCase("Grouped results need visible labels and declared metrics")
    left = _index_groups(reference, names, labels)
    right = _index_groups(student, actual_names, labels)
    if limited:
        if not reference_labels <= actual_names or not right.keys() < left.keys():
            raise UnsupportedCase("Limited groups must form a strict subset")
        return [Finding("MISSING_DOCUMENT", expected_count=len(left), actual_count=len(right))]
    if left.keys() != right.keys():
        if left.keys() < right.keys():
            # Even without every label, unique shared keys prove a different group set.
            return [Finding("WRONG_DOCUMENT_SET", path="$")]
        if ignore_projection and len(labels) == 1 and names == actual_names and left.keys().isdisjoint(right):
            return [Finding("WRONG_DOCUMENT_SET")]
        raise UnsupportedCase("Group membership differs")
    if not reference_labels <= actual_names:
        raise UnsupportedCase("Matching group keys do not establish missing label values")
    missing = computed.keys() - actual_names
    extra = actual_names - names
    aliases = {}
    # A rename explains both differences. Resolve it before charging for missing or extra fields.
    if missing and extra:
        if not allow_aliases:
            raise UnsupportedCase("Cannot distinguish renamed metrics from extra fields")
        aliases = metric_aliases(left, right, computed, extra)
        missing.clear()
        extra.clear()
    findings = []
    if not ignore_projection:
        findings.extend(Finding("EXTRA_FIELD", name, f"$[*].{name}") for name in sorted(extra))
    for name in sorted(missing):
        findings.append(Finding("MISSING_COMPUTED_FIELD", name, f"$[*].{name}"))
    if list(left) != list(right):
        if reference_order:
            findings.append(Finding("ORDER_MISMATCH", path="$"))
        else:
            findings.append(Finding("ACCEPTABLE_ORDER_DIFFERENCE"))
    findings.extend(alias_findings(aliases, computed))
    findings.extend(_metric_findings(left, right, labels, computed, arrays, aliases, missing))
    return findings

def _metric_findings(left, right, labels, computed, arrays, aliases, missing):
    """Compare the computed fields for each group and report any violations."""
    findings = []
    accepted_paths = set()
    for key, row in left.items():
        student = right[key]
        selector = ", ".join(f"{name}={row[name].data!r}" for name in labels)
        for name, rule in computed.items():
            if name in missing:
                continue
            ref, actual = row[name], student[aliases.get(name, name)]
            location = f"$[{selector}].{name}" if selector else f"$[0].{name}"
            if rule.get("role") not in {"array", "pushArray"}:
                findings.extend(computed_difference(ref, actual, rule, name, location))
                continue
            if ref.kind != Kind.ARRAY or actual.kind != Kind.ARRAY:
                raise UnsupportedCase("Grouped array output requires two arrays")
            # Report incomplete group projections by column, isolated array errors by group.
            if missing:
                location = f"$[*].{name}"
            for issue in compare_array((name,), ref, actual, arrays, location, accepted_paths):
                if not missing or issue not in findings:
                    findings.append(issue)
    return findings + accepted_array_findings(accepted_paths)

def check_count_order(rows, order):
    """Check that the count order is consistent with the declared sort order."""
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
