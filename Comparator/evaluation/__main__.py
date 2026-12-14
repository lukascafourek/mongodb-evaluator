"""Command-line interface for grading document database test cases."""
import argparse
from importlib import import_module
import json
import sys
from pathlib import Path
if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from Comparator.evaluation.run_report import run_cases, save_report

# The default backend module to use for evaluation if none is specified.
DEFAULT_BACKEND = "Comparator.evaluation.adapters.basic_tests"

def main(argv=None):
    """Run the evaluation CLI with the provided arguments."""
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("case_directory", type=Path, nargs="?")
    selection.add_argument("--all", action="store_true", help="grade every supported case")
    parser.add_argument("--live", action="store_true", help="obtain results from the live backend")
    parser.add_argument("--shared-containers", action="store_true",
                        help="reuse live resources across a batch")
    parser.add_argument("--output", type=Path, help="write the run report to this new JSON file")
    parser.add_argument("--backend", default=DEFAULT_BACKEND, metavar="MODULE",
                        help="import path of a trusted, installed document database adapter")
    args = parser.parse_args(argv)
    if args.shared_containers and not (args.all and args.live):
        parser.error("--shared-containers requires --all --live")
    try:
        backend = import_module(args.backend)
    except ImportError as exc:
        parser.error(f"Cannot load backend {args.backend}: {exc}")
    required = ["load_case", "inspect_query", "session"]
    if args.all:
        required.append("case_directories")
    if any(not callable(getattr(backend, key, None)) for key in required) or not hasattr(backend, "SUPPORTED_COMMANDS"):
        parser.error(f"Incomplete evaluation backend: {args.backend}")
    if args.live and not getattr(backend, "LIVE_SOURCE", None):
        parser.error(f"Backend does not declare a live result source: {args.backend}")
    if args.all:
        directories = getattr(backend, "live_case_directories", backend.case_directories)\
            if args.live else backend.case_directories
        folders = list(directories())
    else:
        folders = [args.case_directory]
    report = run_cases(folders, "batch" if args.all else "single",
                       live=args.live, shared=args.shared_containers, backend=backend)
    try:
        destination = save_report(report, args.output)
    except OSError as exc:
        parser.exit(2, f"Cannot save evaluation report: {exc}\n")
    print(f"Evaluation log: {destination.resolve()}", file=sys.stderr)
    if args.all:
        print(json.dumps(report, indent=2))
    else:
        record = report["cases"][0]
        if "grade" in record:
            print(json.dumps(record["grade"], indent=2))
        else:
            print(f"{record['caseId']}: {record['error']['message']}", file=sys.stderr)
    return 0 if "runtimeError" not in report and report["statusCounts"].get("graded", 0) == len(folders) else 2

if __name__ == "__main__":
    sys.exit(main())
