"""Score supported findings and serialize the fixture output profile."""
from math import prod
from decimal import Decimal, ROUND_HALF_UP
from Comparator.evaluation.contracts.configuration import issue_catalog
from Comparator.evaluation.contracts.output import OUTPUT

MESSAGES = {"ACCEPTABLE_ARRAY_ORDER_DIFFERENCE": "The elements at {path} are in a different order. This task accepts that order.",
            "ACCEPTABLE_ORDER_DIFFERENCE": "The documents are in a different order. This task accepts that order.",
            "ACCEPTABLE_PROJECTION_DIFFERENCE": "The common fields identify the same rows. This task accepts different projections.",
            "ARRAY_ORDER_MISMATCH": "Return the elements at {path} in the required order.",
            "EXTRA_ARRAY_ITEM": "Remove the extra array occurrences at {path}.",
            "EXTRA_DOCUMENT": "Your query returned {actualCount} documents instead of {expectedCount}. Check the filter.",
            "EXTRA_FIELD": "Remove the extra field '{field}' from the projection.",
            "FIELD_NAME_MISMATCH_ACCEPTED": "The renamed computed fields match their reference values.",
            "FORBIDDEN_COMMAND_USED": "The task forbids '{command}'. Use an allowed operation.",
            "INVALID_OUTPUT": "The stored student result is not valid in the declared format.",
            "MISSING_COMPUTED_FIELD": "Return the computed field '{field}' for each group.",
            "MISSING_DOCUMENT": "Your query returned {actualCount} of the {expectedCount} required documents. Check the filter.",
            "MISSING_FIELD": "Include the required field '{field}' in the projection.",
            "MISSING_REQUIRED_LIMIT": "Limit the result to {expectedLimit} rows.",
            "NESTED_ARRAY_TRUNCATED": "Include all required array occurrences at {path}.",
            "NO_COMMON_VISIBLE_FIELDS": "The results share no visible fields that identify matching documents.",
            "ORDER_MISMATCH": "Return the groups in the required reference order.",
            "QUERY_EVIDENCE_UNAVAILABLE": "The required computation cannot be verified from the query.",
            "REQUIRED_COMMAND_MISSING": "Use the required command '{command}' in your query.",
            "RESULT_SHAPE_MISMATCH": "Return the result in the required shape.",
            "UNALLOWED_COMPUTED_FIELD_ALIAS": "Use an allowed name for the computed field '{field}'.",
            "WRONG_COMPUTED_VALUE": "Check the computed value returned at {path}.",
            "WRONG_DOCUMENT_SET": "The returned rows identify different documents. Check the filter.",
            "WRONG_FIELD_VALUE": "Check the value returned at {path}.",
            "WRONG_LIMIT_VALUE": "Use the required limit {expected} instead of {actual}.",
            "WRONG_SINGLE_METRIC": "Check the numeric result of your query.",
            "WRONG_SKIP_VALUE": "Use the required offset {expected} instead of {actual}.",}

COMPUTED_ERRORS = {"MISSING_COMPUTED_FIELD", "WRONG_COMPUTED_VALUE"}

def issue_policy(finding, config):
    """Select the severity and weight for a finding based on the configuration."""
    choices = issue_catalog()[finding.code]
    if finding.code in COMPUTED_ERRORS:
        primary = any(rule["referenceField"] == finding.field and rule.get("isPrimaryGoal")
                      for rule in config["computedFields"])
        severity = "SEVERE" if primary else "PARTIAL"
    else:
        severity, = choices
    weight = choices[severity]
    # Apply the field default first so a code override and then a field-specific rule can take precedence.
    if finding.code == "MISSING_FIELD":
        weight = config["fieldDefaults"]["regularField"]["missingWeight"]
    weight = config["scoring"]["weights"].get(finding.code, weight)
    if finding.weight_override is not None:
        weight = finding.weight_override
    if finding.code == "MISSING_FIELD":
        weight = config["regularFields"].get(finding.field, {}).get("missingWeight", weight)
    return severity, None if weight == "null" else Decimal(str(weight))

def serialize_issue(finding, weight):
    """Include the finding details and the computed weight in the output profile."""
    issue = {"code": finding.code, "weight": None if weight is None else float(weight)}
    for key, value in (("field", finding.field), ("path", finding.path), ("command", finding.command),
                       ("expectedCount", finding.expected_count), ("expectedLimit", finding.expected_limit),
                       ("actualCount", finding.actual_count)):
        if value is not None:
            issue[key] = value
    if finding.code in COMPUTED_ERRORS:
        issue["referenceField"] = finding.field
    if finding.fields:
        issue["fields"] = list(finding.fields)
    if finding.diagnostic_values is not None:
        issue["expected"], issue["actual"] = finding.diagnostic_values
    if finding.affected_ids:
        issue["affectedDocuments"] = list(finding.affected_ids)
        issue["occurrenceCount"] = len(finding.affected_ids)
    issue["message"] = MESSAGES[finding.code].format(**issue)
    return issue

def aggregate(coefficients, scoring):
    """Combine the weights of all findings into a single coefficient according to the scoring configuration."""
    precision = Decimal(1).scaleb(-scoring["roundingDecimals"])
    mode = scoring["aggregationMode"]
    if mode == "minimumIssueWeight":
        coefficient = min(coefficients)
    elif mode == "productIssueWeights":
        coefficient = prod(coefficients)
    elif mode == "sumIssuePenalties":
        coefficient = max(Decimal(0), 1 - sum(1 - weight for weight in coefficients))
    else:
        raise ValueError(f"Unknown scoring mode: {mode}")
    return coefficient.quantize(precision, rounding=ROUND_HALF_UP)

def fixture_grade(task_id, case_id, findings, config):
    """Resolve the findings into a single verdict and weight, and serialize the output profile."""
    issues = []
    severities = set()
    coefficients = [Decimal(1)]
    for finding in findings:
        severity, weight = issue_policy(finding, config)
        severities.add(severity)
        issues.append(serialize_issue(finding, weight))
        if weight is not None:
            coefficients.append(weight)
    if "SEVERE" in severities:
        verdict = "INCORRECT"
    elif "REVIEW" in severities:
        verdict = "NEEDS_REVIEW"
    elif "PARTIAL" in severities:
        verdict = "PARTIALLY_CORRECT"
    else:
        verdict = "CORRECT"
    weight = None if verdict == "NEEDS_REVIEW" else float(aggregate(coefficients, config["scoring"]))
    grade = {"taskId": task_id, "caseId": case_id, "verdict": verdict, "weight": weight, "issues": issues}
    OUTPUT.validate(grade)
    return grade
