"""Record the results and execution diagnostics of one prepared evaluation run."""
import json
import platform
import time
import traceback
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
from jsonschema import ValidationError
from Comparator.evaluation.model import UnsupportedCase
from Comparator.evaluation.contracts.configuration import ConfigurationError
from Comparator.evaluation.contracts.output import configuration_grade
from Comparator.evaluation.coordinator import evaluate_resolved, prepare_config

LOG_DIR = Path(__file__).resolve().parent / "logs"

def run_cases(folders, mode, *, live=False, shared=False, backend=None):
    """Evaluate a set of cases and return a report of the results and execution diagnostics."""
    if backend is None:
        from Comparator.evaluation.adapters import basic_tests as backend
    if shared and (not live or mode != "batch"):
        raise ValueError("Shared containers require a live batch")
    started = datetime.now(timezone.utc)
    records = []
    batch = {}
    pending = []
    # Resolve each case and prepare its configuration, recording any failures.
    for folder in folders:
        tick = time.perf_counter()
        record = {"caseId": folder.name, "directory": str(folder.resolve())}
        case = None
        try:
            case = backend.load_case(folder)
            record["caseId"] = case.case_id
            config = prepare_config(case, backend)
        except ConfigurationError as exc:
            task_id = case.task_id if case is not None else exc.task_id
            case_id = case.case_id if case is not None else exc.case_id
            if task_id is not None and case_id is not None:
                try:
                    grade = configuration_grade(task_id, case_id, exc)
                except ValidationError as invalid_identity:
                    # An invalid identity in the configuration is a failure of the case, not of the evaluation.
                    record_failure(record, invalid_identity)
                else:
                    record.update(caseId=case_id, status="graded", grade=grade)
            else:
                record_failure(record, exc)
        except Exception as exc:
            record_failure(record, exc)
        else:
            pending.append((folder, case, config, record))
        record["durationMs"] = round((time.perf_counter() - tick) * 1000, 3)
        records.append(record)
    try:
        if pending:
            with backend.session(live=live, shared=shared, batch=batch) as provider_for:
                for folder, case, config, record in pending:
                    tick = time.perf_counter()
                    try:
                        with provider_for(folder, record) as provider:
                            grade = evaluate_resolved(case, provider, backend, config)
                        record.update(grade=grade, status="graded")
                    except Exception as exc:
                        record_failure(record, exc)
                    record["durationMs"] += round((time.perf_counter() - tick) * 1000, 3)
    except Exception as exc:
        # Shared setup and cleanup failures belong to the batch report.
        error = {"type": type(exc).__name__, "message": str(exc)}
        batch["runtimeError"] = error
        for _, _, _, record in pending:
            if "status" not in record:
                record.update(status="error", error=error)
    return {**batch,
            "runId": uuid4().hex,
            "source": backend.LIVE_SOURCE if live else "prepared",
            "mode": mode,
            "startedAt": started.isoformat(),
            "finishedAt": datetime.now(timezone.utc).isoformat(),
            "python": platform.python_version(),
            "caseCount": len(records),
            "statusCounts": dict(Counter(r["status"] for r in records)),
            "verdictCounts": dict(Counter(r["grade"]["verdict"] for r in records if "grade" in r)),
            "cases": records}

def record_failure(record, exc):
    """Record the failure of a case evaluation in the given record dictionary."""
    record["status"] = "unsupported" if isinstance(exc, UnsupportedCase) else "error"
    record["error"] = {"type": type(exc).__name__, "message": str(exc)}
    if not isinstance(exc, (OSError, ValueError, KeyError, ValidationError)):
        record["error"]["traceback"] = traceback.format_exc()

def save_report(report, destination):
    """Write a report to a new JSON file and return its path."""
    if destination is None:
        day = report["startedAt"][:10]
        destination = LOG_DIR / f"evaluation-{day}-{report['runId']}.json"
    destination.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    with destination.open("x", encoding="utf-8") as stream:
        stream.write(data)
    return destination
