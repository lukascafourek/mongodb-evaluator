"""Select the appropriate comparison for the reference and student results and return a list of findings."""
from Comparator.evaluation.comparison.fields import compare_keyed_rows, compare_single_document
from Comparator.evaluation.comparison.groups import check_count_order, compare_group_values
from Comparator.evaluation.comparison.rows import compare, compare_scalar_result, compare_visible_rows
from Comparator.evaluation.model import Finding, UnsupportedCase
from Comparator.values import Kind

def computed_field_index(rules):
    """Index the computed field rules by their reference field name and check for duplicates."""
    indexed = {rule["referenceField"]: rule for rule in rules}
    if len(indexed) != len(rules):
        raise UnsupportedCase("Computed field names must be unambiguous")
    return indexed

def _compare_distinct(ref_rows, stud_rows):
    """Only keep result differences when the reference and student results have comparable shapes."""
    if (ref_rows.shape == "rows" and stud_rows.shape == "values"
            and any(value.kind != Kind.DOCUMENT for value in stud_rows.occurrences)):
        return [Finding("RESULT_SHAPE_MISMATCH")]
    raise UnsupportedCase("Distinct results require comparable element shapes")

def _compare_derived(student, ref_rows, stud_rows, arrays):
    """Keep result differences even when evidence for a required calculation is missing."""
    if ref_rows.shape != "rows" or stud_rows.shape != "rows" or student.windows:
        raise UnsupportedCase("Derived value checks require unwindowed rows")
    findings = compare(ref_rows.occurrences, stud_rows.occurrences, arrays)
    if getattr(student, "lineage_complete", False):
        raise UnsupportedCase("Derived value verification requires lineage comparison")
    return findings + [Finding("QUERY_EVIDENCE_UNAVAILABLE")]

def compare_results(config, reference, student, ref_rows, stud_rows):
    """Choose the appropriate comparison for the reference and student results and return a list of findings."""
    if reference.collection != student.collection:
        raise UnsupportedCase("Queries read different collections")
    if reference.windows:
        raise UnsupportedCase("Query windows require additional evaluation")
    shapes = ref_rows.shape, stud_rows.shape
    if "values" in shapes:
        return _compare_distinct(ref_rows, stud_rows)
    if any(rule.get("requireDerivedValue") for rule in config["computedFields"]):
        return _compare_derived(student, ref_rows, stud_rows, config["arrays"])
    rules = computed_field_index(config["computedFields"])
    roles = {rule.get("role") for rule in rules.values()}
    order = config["order"]["mode"]
    projection = config["projection"]
    by_count = order == "byFields"
    by_reference = order == "matchReferenceOrder"
    needs_groups = by_count or bool(roles & {"array", "pushArray"})
    integer_count = sum(rule.get("dataType") == "int" for rule in rules.values())
    if 0 < integer_count < len(rules):
        raise UnsupportedCase("Mixed integer and role-based metrics require separate evaluation")
    grouped = (bool(rules) or by_count) and reference.command_presence("$group") and student.command_presence("$group")
    metrics = grouped and roles <= {"avg", "count", "secondary"}
    rows = shapes == ("rows", "rows")
    if "secondary" in roles and not metrics:
        raise UnsupportedCase("Secondary metric comparison requires grouped results")
    if by_reference and not (metrics and rows):
        raise UnsupportedCase("Reference order comparison requires grouped numeric metrics")
    if needs_groups:
        if not grouped or student.windows or projection["mode"] != "exactReferenceShape":
            raise UnsupportedCase("Computed group comparison needs unwindowed grouped document results")
    elif "scalar" in shapes:
        findings = compare_scalar_result(ref_rows, stud_rows, config["scalar"])
        if student.windows and not any(issue.code == "RESULT_SHAPE_MISMATCH" for issue in findings):
            raise UnsupportedCase("Query windows require additional evaluation")
        return findings
    elif not integer_count and not (metrics and (by_reference or projection["mode"] == "ignore")):
        return document_findings(config, student, ref_rows, stud_rows, rules)
    if not rows or projection["paths"] or any(config["numeric"]["double"].values()):
        raise UnsupportedCase("Metrics require document rows and supported numeric settings")
    left, right = ref_rows.occurrences, stud_rows.occurrences
    # A final limit of one can hide entire groups. The group matcher still checks membership.
    if student.windows and not (metrics and getattr(student, "final_single_limit", False)
                                and len(right) == 1 < len(left)):
        raise UnsupportedCase("Unexpected window on computed results")
    if by_count:
        check_count_order(left, config["order"])
        check_count_order(right, config["order"])
    defaults = config["fieldDefaults"]["computedField"]
    aliases = not needs_groups and defaults["allowDifferentName"] and not defaults["allowedAliases"]
    return compare_group_values(left, right, rules, config["arrays"], reference_order=by_reference,
                                limited=bool(student.windows), allow_aliases=aliases,
                                ignore_projection=projection["mode"] == "ignore")

def document_findings(config, student, ref_rows, stud_rows, computed):
    """Compare document rows and return a list of findings."""
    if not ref_rows.occurrences:
        raise UnsupportedCase("Empty reference results require separate evidence checks")
    projection = config["projection"]
    arrays = config["arrays"]
    left, right = ref_rows.occurrences, stud_rows.occurrences
    double = config["numeric"]["double"]
    tolerance = any(double.values())
    if computed and tolerance:
        raise UnsupportedCase("Combined Double and computed-field tolerances require separate evaluation")
    if (computed or tolerance) and projection["mode"] == "ignore":
        raise UnsupportedCase("Numeric policies require matched rows with visible identifiers")
    if computed or tolerance or projection["paths"]:
        if student.windows:
            raise UnsupportedCase("Query windows require additional evaluation")
        return compare_keyed_rows(left, right, arrays, projection, computed, double)
    if projection["mode"] == "ignore":
        findings = compare_visible_rows(left, right, arrays)
        # A student window cannot explain rows outside the unwindowed reference set.
        if student.windows and not any(issue.code == "WRONG_DOCUMENT_SET" for issue in findings):
            raise UnsupportedCase("Query windows require additional evaluation")
        return findings
    if ref_rows.shape == "document" and projection["mode"] == "exactReferenceShape":
        if student.windows and not getattr(student, "final_single_limit", False):
            raise UnsupportedCase("Single-document comparison requires an unwindowed result or a final limit of one")
        if len(right) != 1:
            raise UnsupportedCase("Single-document comparison requires exactly one student document")
        return compare_single_document(left[0], right[0], arrays)
    if student.windows:
        raise UnsupportedCase("Query windows require additional evaluation")
    return compare(left, right, arrays)
