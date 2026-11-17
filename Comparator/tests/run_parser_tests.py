"""Run the three parser test modules and save a JSON record of each run."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
from importlib import metadata
import json
from pathlib import Path
import platform
import subprocess
import sys
import time
import unittest
from uuid import uuid4

REPO_ROOT = Path(__file__).resolve().parents[2]
TEST_MODULES = ("Comparator.tests.parsing.test_queries",
                "Comparator.tests.parsing.test_results",
                "Comparator.tests.parsing.test_parser_fixtures",)
STATUSES = ("passed", "failed", "error", "skipped", "expected_failure", "unexpected_success", "interrupted")

def utc_now():
    """Return an ISO timestamp with an explicit UTC offset."""
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")

def safe_value(value):
    """Make subtest parameters JSON-compatible without losing their text."""
    if value is None or isinstance(value, (str, bool, int, float)):
        return value
    if isinstance(value, (tuple, list)):
        return [safe_value(item) for item in value]
    if isinstance(value, dict):
        return {str(key): safe_value(item) for key, item in value.items()}
    return repr(value)

def git_value(*args):
    """Read Git metadata without failing when the folder is not a checkout."""
    try:
        process = subprocess.run(["git", "-C", str(REPO_ROOT), *args],
                                 capture_output=True, text=True, check=False, timeout=5,)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return process.stdout.strip() if process.returncode == 0 else None

def run_metadata():
    """Record the environment needed to reproduce a parser test failure."""
    dependencies = {}
    for package in ("pymongo", "tree-sitter", "tree-sitter-javascript"):
        try:
            dependencies[package] = metadata.version(package)
        except metadata.PackageNotFoundError:
            dependencies[package] = None
    return {"python": sys.version.split()[0],
            "platform": platform.platform(),
            "dependencies": dependencies,
            "git": {
                "commit": git_value("rev-parse", "HEAD"),
                "branch": git_value("branch", "--show-current"),
                "dirty": None if (status := git_value("status", "--porcelain")) is None else bool(status),},}

class LoggingTestResult(unittest.TextTestResult):
    """Record parent methods and every unittest subTest, including failures."""
    def __init__(self, stream, descriptions, verbosity):
        super().__init__(stream, descriptions, verbosity)
        self.records = []
        self._active = {}

    def startTest(self, test):
        super().startTest(test)
        record = {"id": test.id(),
                  "module": test.id().rsplit(".", 2)[0],
                  "status": "running",
                  "duration_ms": None,
                  "details": None,
                  "subtests": [],}
        self.records.append(record)
        self._active[test.id()] = (time.perf_counter(), record)

    def _set_status(self, test, status, details=None):
        """Store a result for the active parent method."""
        record = self._active[test.id()][1]
        record["status"] = status
        record["details"] = details

    def _error_details(self, test, err):
        """Keep exception messages and full tracebacks for debugging."""
        return {"type": err[0].__name__,"message": str(err[1]),"traceback": self._exc_info_to_string(err, test),}

    def addSuccess(self, test):
        super().addSuccess(test)
        self._set_status(test, "passed")

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self._set_status(test, "failed", self._error_details(test, err))

    def addError(self, test, err):
        super().addError(test, err)
        self._set_status(test, "error", self._error_details(test, err))

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        if hasattr(test, "test_case") and hasattr(test, "params"):
            record = self._active[test.test_case.id()][1]
            record["subtests"].append({"id": test.id(),
                                       "parameters": safe_value(dict(test.params)),
                                       "status": "skipped",
                                       "details": {"reason": reason},})
        else:
            self._set_status(test, "skipped", {"reason": reason})

    def addExpectedFailure(self, test, err):
        super().addExpectedFailure(test, err)
        self._set_status(test, "expected_failure", self._error_details(test, err))

    def addUnexpectedSuccess(self, test):
        super().addUnexpectedSuccess(test)
        self._set_status(test, "unexpected_success")

    def addSubTest(self, test, subtest, err):
        super().addSubTest(test, subtest, err)
        status = "passed" if err is None else ("failed" if issubclass(err[0], test.failureException) else "error")
        self._active[test.id()][1]["subtests"].append({"id": subtest.id(),
                                                       "parameters": safe_value(dict(subtest.params)),
                                                       "status": status,
                                                       "details": self._error_details(subtest, err) if err else None,})

    def stopTest(self, test):
        start, record = self._active.pop(test.id())
        record["duration_ms"] = round((time.perf_counter() - start) * 1000, 3)
        if record["status"] == "running":
            substatus = [sub["status"] for sub in record["subtests"]]
            record["status"] = "error" if "error" in substatus else "failed" if "failed" in substatus \
                else "skipped" if "skipped" in substatus else "interrupted"
        super().stopTest(test)

def counts(items):
    """Count statuses for a collection of test or subtest records."""
    result = {status: 0 for status in STATUSES}
    for item in items:
        result[item["status"]] += 1
    return {"total": len(items), **result}

def summarize(records):
    """Keep unittest method counts separate from subtest/check counts."""
    children = [child for record in records for child in record["subtests"]]
    by_module = {}
    for record in records:
        module = by_module.setdefault(record["module"], [])
        module.append(record)
    modules = {}
    for module, tests in sorted(by_module.items()):
        nested = [child for test in tests for child in test["subtests"]]
        modules[module] = {"methods": counts(tests),
                           "subtests": counts(nested),
                           "displayed_checks": len(tests) + len(nested),}
    return {"methods": counts(records),
            "subtests": counts(children),
            "displayed_checks": len(records) + len(children),
            "by_module": modules,}

def main(argv=None):
    """Run parser tests, print their outcome, and save a fresh JSON log."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=REPO_ROOT / "Comparator" / "tests" / "logs",
                        help="directory for run logs (default: Comparator/tests/logs)",)
    options = parser.parse_args(argv)
    if str(REPO_ROOT) not in sys.path:
        sys.path.insert(0, str(REPO_ROOT))
    started_at = utc_now()
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ") + "-" + uuid4().hex[:8]
    environment = run_metadata()
    suite = unittest.defaultTestLoader.loadTestsFromNames(TEST_MODULES)
    runner = unittest.TextTestRunner(verbosity=2, resultclass=LoggingTestResult)
    result = runner.run(suite)
    finished_at = utc_now()
    summary = summarize(result.records)
    report = {"schema_version": 1,
              "run_id": run_id,
              "started_at": started_at,
              "finished_at": finished_at,
              "success": result.wasSuccessful(),
              "environment": environment,
              "test_modules": list(TEST_MODULES),
              "summary": summary,
              "tests": result.records,}
    options.output_dir.mkdir(parents=True, exist_ok=True)
    log_path = options.output_dir / ("parser-tests-" + run_id + ".json")
    with log_path.open("x", encoding="utf-8") as file:
        json.dump(report, file, ensure_ascii=False, indent=2)
        file.write("\n")
    print("Parser test log: " + str(log_path.resolve()))
    print("Methods: {methods}; subtests: {subtests}; total reported checks: {checks}".format(
        methods=summary["methods"]["total"],
        subtests=summary["subtests"]["total"],
        checks=summary["displayed_checks"],))
    return 0 if result.wasSuccessful() else 1

if __name__ == "__main__":
    sys.exit(main())
