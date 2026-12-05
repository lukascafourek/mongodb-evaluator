"""Score supported findings and serialize the fixture output profile."""
from math import prod
from decimal import Decimal, ROUND_HALF_UP
from Comparator.evaluation.contracts.configuration import issue_weights
from Comparator.evaluation.contracts.output import OUTPUT

MESSAGES = {"ACCEPTABLE_ARRAY_ORDER_DIFFERENCE": "The elements at {path} are in a different order. This task accepts that order.",
            "ACCEPTABLE_ORDER_DIFFERENCE": "The documents are in a different order. This task accepts that order.",
            "ACCEPTABLE_PROJECTION_DIFFERENCE": "The common fields identify the same rows. This task accepts different projections.",
            "ARRAY_ORDER_MISMATCH": "Return the elements at {path} in the required order.",
            "EXTRA_ARRAY_ITEM": "Remove the extra array occurrences at {path}.",
            "EXTRA_DOCUMENT": "Your query returned {actualCount} documents instead of {expectedCount}. Check the filter.",
            "EXTRA_FIELD": "Remove the extra field '{field}' from the projection.",
            "FORBIDDEN_COMMAND_USED": "The task forbids '{command}'. Use an allowed operation.",
            "MISSING_DOCUMENT": "Your query returned {actualCount} of the {expectedCount} required documents. Check the filter.",
            "MISSING_FIELD": "Include the required field '{field}' in the projection.",
            "NESTED_ARRAY_TRUNCATED": "Include all required array occurrences at {path}.",
            "NO_COMMON_VISIBLE_FIELDS": "The results share no visible fields that identify matching documents.",
            "REQUIRED_COMMAND_MISSING": "Use the required command '{command}' in your query.",
            "RESULT_SHAPE_MISMATCH": "Return the result in the required shape.",
            "WRONG_COMPUTED_VALUE": "Check the computed value returned at {path}.",
            "WRONG_DOCUMENT_SET": "The returned rows identify different documents. Check the filter.",
            "WRONG_FIELD_VALUE": "Check the value returned at {path}.",
            "WRONG_SINGLE_METRIC": "Check the numeric result of your query.",}

def fixture_grade(task_id, case_id, findings, scoring, *, regular_fields, field_defaults):
    """Combine the findings and scoring rules to produce a grade for the fixture."""
    weights = {**issue_weights(), "MISSING_FIELD": field_defaults["regularField"]["missingWeight"],
               **scoring["weights"]}
    issues = []
    coefficients = [Decimal(1)]
    for finding in findings:
        raw_weight = weights[finding.code] if finding.weight_override is None else finding.weight_override
        if finding.code == "MISSING_FIELD":
            raw_weight = regular_fields.get(finding.field, {}).get("missingWeight", raw_weight)
        weight = None if raw_weight == "null" else Decimal(str(raw_weight))
        issue = {"code": finding.code, "weight": None if weight is None else float(weight)}
        if finding.field is not None:
            issue["field"] = finding.field
        if finding.path is not None:
            issue["path"] = finding.path
        if finding.command is not None:
            issue["command"] = finding.command
        if finding.expected_count is not None:
            issue["expectedCount"] = finding.expected_count
            issue["actualCount"] = finding.actual_count
        if finding.diagnostic_values is not None:
            issue["expected"], issue["actual"] = finding.diagnostic_values
        if finding.affected_ids:
            issue["affectedDocuments"] = list(finding.affected_ids)
            issue["occurrenceCount"] = len(finding.affected_ids)
        issue["message"] = MESSAGES[finding.code].format(**issue)
        issues.append(issue)
        if weight is not None:
            coefficients.append(weight)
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
    coefficient = coefficient.quantize(precision, rounding=ROUND_HALF_UP)
    # A rounded coefficient of zero or one can still describe a partially correct submission.
    codes = {finding.code for finding in findings}
    if codes & {"RESULT_SHAPE_MISMATCH", "WRONG_SINGLE_METRIC", "EXTRA_DOCUMENT", "WRONG_DOCUMENT_SET",
                "WRONG_FIELD_VALUE", "MISSING_DOCUMENT", "REQUIRED_COMMAND_MISSING", "FORBIDDEN_COMMAND_USED"}:
        verdict = "INCORRECT"
    elif "NO_COMMON_VISIBLE_FIELDS" in codes:
        verdict = "NEEDS_REVIEW"
    elif codes & {"WRONG_COMPUTED_VALUE", "EXTRA_FIELD", "MISSING_FIELD", "ARRAY_ORDER_MISMATCH",
                  "EXTRA_ARRAY_ITEM", "NESTED_ARRAY_TRUNCATED"}:
        verdict = "PARTIALLY_CORRECT"
    else:
        verdict = "CORRECT"
    grade = {"taskId": task_id, "caseId": case_id, "verdict": verdict,
             "weight": None if verdict == "NEEDS_REVIEW" else float(coefficient), "issues": issues}
    OUTPUT.validate(grade)
    return grade
