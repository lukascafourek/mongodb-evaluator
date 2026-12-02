"""Check the schema and diagnostic accounting of a completed extended product grade."""
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from math import prod
from jsonschema import Draft202012Validator
from Comparator.evaluation.contracts.configuration import COMMON, read_json
from Comparator.evaluation.model import UnsupportedCase

OUTPUT = Draft202012Validator(read_json(COMMON / "comparator_output_schema.json"))
COUNTS = {"PARTIAL": "partialIssuesCount", "SEVERE": "severeIssuesCount", "INFO": "informationalIssuesCount",
          "REVIEW": "reviewIssuesCount", "CONFIG": "configurationIssuesCount"}

def configuration_decision(error):
    """Return a configuration failure verdict and issue for a given error."""
    issue = {"code": error.code, "weight": None, "message": str(error)}
    for name in ("path", "field", "command"):
        value = getattr(error, name)
        if value is not None:
            issue[name] = value
    return {"verdict": "CONFIG_ERROR", "weight": None, "issues": [issue]}

def configuration_grade(task_id, case_id, error):
    """Serialize a configuration failure verdict and issue for a given error."""
    grade = {"taskId": task_id, "caseId": case_id, **configuration_decision(error)}
    OUTPUT.validate(grade)
    return grade

def check_product_diagnostics(candidate, rounding_decimals):
    """Return schema validity, accounting validity and violations for an extended product grade."""
    violations = set()
    issue_fields = {"message": "missing_issue_message", "causeId": "missing_issue_cause_id"}
    for error in OUTPUT.iter_errors(candidate):
        if error.validator == "required" and list(error.path)[:1] == ["issues"]:
            for field in error.validator_value:
                if field not in error.instance:
                    violations.add(issue_fields.get(field, "invalid_output_schema"))
        else:
            violations.add("invalid_output_schema")
    if violations:
        return False, False, violations
    if (candidate.get("outputProfile") != "extended" or candidate.get("executionStatus") != "completed"
            or candidate.get("aggregationMode") != "productIssueWeights" or candidate["weight"] is None):
        raise UnsupportedCase("Diagnostic accounting requires a completed numeric extended product grade")
    issues = candidate["issues"]
    counts = Counter(issue["severity"] for issue in issues)
    summary = candidate["summary"]
    if (summary["totalIssuesCount"] != len(issues)
            or any(summary[field] != counts[severity] for severity, field in COUNTS.items())):
        violations.add("summary_issue_count_mismatch")
    precision = Decimal(1).scaleb(-rounding_decimals)
    # Compare one penalty per cause with the product obtained by charging every occurrence.
    weights = {}
    repeated = Decimal(1)
    for issue in issues:
        if issue["weight"] is None:
            raise UnsupportedCase("Numeric product accounting requires numeric issue weights")
        cause = (issue.get("datasetId"), issue["causeId"])
        weight = Decimal(str(issue["weight"]))
        weights[cause] = min(weight, weights.get(cause, weight))
        repeated *= weight ** issue.get("occurrenceCount", 1)
    actual = Decimal(str(candidate["weight"]))
    expected = prod(weights.values(), start=Decimal(1))
    if actual != expected.quantize(precision, rounding=ROUND_HALF_UP):
        duplicate = actual == repeated.quantize(precision, rounding=ROUND_HALF_UP)
        violations.add("duplicate_cause_penalty" if duplicate else "aggregate_weight_mismatch")
    return True, not violations, violations
