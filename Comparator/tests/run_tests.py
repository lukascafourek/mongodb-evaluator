"""Run the Comparator test suite and save a JSON log of the results."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
from importlib import metadata
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time
import unittest
from unittest.mock import patch
from uuid import uuid4

REPO_ROOT = Path(__file__).resolve().parents[2]
SUITES = {"parser": "tests/parsing", "components": "tests/components",
          "runtime": "tests/runtime", "evaluation": "tests/evaluation", "tools": "tools"}
STATUSES = ("passed", "failed", "error", "skipped", "expected_failure", "unexpected_success", "interrupted")

def utc_now():
    """Return the current UTC time in ISO 8601 format with microsecond precision."""
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")

def safe_value(value):
    """Make a value safe for JSON serialization by converting non-serializable types to strings."""
    if value is None or isinstance(value, (str, bool, int, float)):
        return value
    if isinstance(value, (tuple, list)):
        return [safe_value(item) for item in value]
    if isinstance(value, dict):
        return {str(key): safe_value(item) for key, item in value.items()}
    return repr(value)

def git_value(*args):
    """Read a value from the git repository, returning None if the command fails."""
    try:
        process = subprocess.run(["git", "-C", str(REPO_ROOT), *args],
                                 capture_output=True, text=True, check=False, timeout=5,)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return process.stdout.strip() if process.returncode == 0 else None

def run_metadata():
    """Record the Python version, platform, installed dependencies, and git commit/branch/dirty status."""
    dependencies = {}
    for package in ("pymongo", "jsonschema", "deepdiff", "hypothesis",
                    "docker", "testcontainers", "mergedeep", "networkx"):
        try:
            dependencies[package] = metadata.version(package)
        except metadata.PackageNotFoundError:
            dependencies[package] = None
    return {"python": sys.version.split()[0],
            "platform": platform.platform(),
            "dependencies": dependencies,
            "git": {"commit": git_value("rev-parse", "HEAD"),
                    "branch": git_value("branch", "--show-current"),
                    "dirty": None if (status := git_value("status", "--porcelain")) is None else bool(status),},}

class LoggingTestResult(unittest.TextTestResult):
    """Record the outcome of each test method and its subtests in a structured format for JSON logging."""

    def __init__(self, stream, descriptions, verbosity):
        """Initialize the test result with an empty list of records and a dictionary for active tests."""
        super().__init__(stream, descriptions, verbosity)
        self.records = []
        self._active = {}

    def startTest(self, test):
        """Open a new record for the test method and store its start time for duration calculation."""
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
        """Store the final status and any diagnostic details for the active test method."""
        record = self._active[test.id()][1]
        record["status"] = status
        record["details"] = details

    def _error_details(self, test, err):
        """Keep the exception type, message, and traceback for JSON logging."""
        return {"type": err[0].__name__,"message": str(err[1]),"traceback": self._exc_info_to_string(err, test),}

    def addSuccess(self, test):
        """Mark the test method as passed and store its final status."""
        super().addSuccess(test)
        self._set_status(test, "passed")

    def addFailure(self, test, err):
        """Record a failed test method with its exception type, message, and traceback."""
        super().addFailure(test, err)
        self._set_status(test, "failed", self._error_details(test, err))

    def addError(self, test, err):
        """Record an error in the test method with its exception type, message, and traceback."""
        super().addError(test, err)
        self._set_status(test, "error", self._error_details(test, err))

    def addSkip(self, test, reason):
        """Attach a skip reason to the test method and mark it as skipped."""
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
        """Record a test method that failed as expected, with its exception type, message, and traceback."""
        super().addExpectedFailure(test, err)
        self._set_status(test, "expected_failure", self._error_details(test, err))

    def addUnexpectedSuccess(self, test):
        """Record a test method that passed unexpectedly, marking it as an unexpected success."""
        super().addUnexpectedSuccess(test)
        self._set_status(test, "unexpected_success")

    def addSubTest(self, test, subtest, err):
        """Append the outcome of a subtest to its parent test method's record, including parameters and status."""
        super().addSubTest(test, subtest, err)
        status = "passed" if err is None else ("failed" if issubclass(err[0], test.failureException) else "error")
        self._active[test.id()][1]["subtests"].append({"id": subtest.id(),
                                                       "parameters": safe_value(dict(subtest.params)),
                                                       "status": status,
                                                       "details": self._error_details(subtest, err) if err else None,})

    def stopTest(self, test):
        """Finalize timing and derive any unresolved method status from its subtests."""
        start, record = self._active.pop(test.id())
        record["duration_ms"] = round((time.perf_counter() - start) * 1000, 3)
        if record["status"] == "running":
            substatus = [sub["status"] for sub in record["subtests"]]
            record["status"] = "error" if "error" in substatus else "failed" if "failed" in substatus \
                else "skipped" if "skipped" in substatus else "interrupted"
        super().stopTest(test)

def counts(items):
    """Count the number of items in each status category, returning a dictionary with totals for each status."""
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
    """Run the Comparator test suite and save a JSON log of the results."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=REPO_ROOT / "Comparator" / "tests" / "logs",
                        help="directory for run logs (default: Comparator/tests/logs)",)
    parser.add_argument("--suite", choices=(*SUITES, "all"), default="all")
    parser.add_argument("--shared-containers", action="store_true",
                        help="enable Docker acceptance with one pair for all supported cases")
    options = parser.parse_args(argv)
    if options.shared_containers and options.suite not in {"all", "runtime"}:
        parser.error("--shared-containers requires the runtime or all suites")
    name = options.suite
    if str(REPO_ROOT) not in sys.path:
        sys.path.insert(0, str(REPO_ROOT))
    started_at = utc_now()
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ") + "-" + uuid4().hex[:8]
    environment = run_metadata()
    directories = SUITES.values() if name == "all" else (SUITES[name],)
    suite = unittest.TestSuite(unittest.defaultTestLoader.discover(
        str(REPO_ROOT / "Comparator" / directory), top_level_dir=str(REPO_ROOT)) for directory in directories)
    runner = unittest.TextTestRunner(verbosity=2, resultclass=LoggingTestResult)
    with patch.dict(os.environ, {"COMPARATOR_SHARED_TEST": "1" if options.shared_containers else "0"}):
        result = runner.run(suite)
    finished_at = utc_now()
    summary = summarize(result.records)
    report = {"schema_version": 1,
              "run_id": run_id,
              "started_at": started_at,
              "finished_at": finished_at,
              "shared_containers": options.shared_containers,
              "success": result.wasSuccessful(),
              "environment": environment,
              "test_modules": sorted(summary["by_module"]),
              "summary": summary,
              "tests": result.records,}
    options.output_dir.mkdir(parents=True, exist_ok=True)
    log_path = options.output_dir / (name + "-tests-" + run_id + ".json")
    with log_path.open("x", encoding="utf-8") as file:
        json.dump(report, file, ensure_ascii=False, indent=2)
        file.write("\n")
    print(name.capitalize() + " test log: " + str(log_path.resolve()))
    print("Methods: {methods}; subtests: {subtests}; total reported checks: {checks}".format(
        methods=summary["methods"]["total"],
        subtests=summary["subtests"]["total"],
        checks=summary["displayed_checks"],))
    return 0 if result.wasSuccessful() else 1

if __name__ == "__main__":
    sys.exit(main())
