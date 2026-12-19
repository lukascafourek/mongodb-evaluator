"""Generate graphs from the prototype selection and a stored-result report."""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path
import matplotlib as mpl
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator

ROOT = Path(__file__).resolve().parents[1]
BASIC = ROOT / "BasicTests"
OUTPUT = ROOT.parent / "results" / "graphs"
INK = "#20384A"
VERDICTS = {"CORRECT": ("Correct", "#86C7A3"),
            "PARTIALLY_CORRECT": ("Partially correct", "#F8CE76"),
            "INCORRECT": ("Incorrect", "#ED9382"),
            "NEEDS_REVIEW": ("Needs review", "#8BBCE5"),
            "CONFIG_ERROR": ("Config. error", "#B6A1D8"),}

def read_csv(path):
    """Read a CSV file with UTF-8-sig encoding and return a list of dictionaries."""
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))

def read_verdicts(selection, report):
    """Use expected grades unless a complete stored-result evaluation was supplied."""
    expected = {row["case_id"]: row["expected_verdict"] for row in selection}
    if len(expected) != len(selection) or not expected:
        raise ValueError("The selection must contain distinct case IDs and cannot be empty.")
    if report is None:
        return expected
    data = json.loads(report.read_text(encoding="utf-8"))
    if data["source"] != "prepared":
        raise ValueError("Use a stored-result report generated with --all and without --live.")
    actual = {}
    for case in data["cases"]:
        key = case["caseId"]
        if case["status"] != "graded" or key in actual:
            raise ValueError(f"Ungraded or duplicate case: {key}")
        actual[key] = case["grade"]["verdict"]
    if actual.keys() != expected.keys():
        raise ValueError("The report must contain exactly the selected cases.")
    return actual

def rule_coverage(selection):
    """Count how many selected cases are covered by each comparison rule and return a horizontal bar chart."""
    names = {r["rule_id"]: r["rule_name"] for r in read_csv(ROOT / "common/comparison_rules.csv")}
    counts = Counter()
    for row in selection:
        counts.update({key.strip() for key in row["rule_ids"].split(";") if key.strip()})
    rules = sorted(counts, key=lambda key: (-counts[key], key))
    fig = Figure(figsize=(8.4, 0.265 * len(rules) + 0.8), layout="constrained")
    ax = fig.subplots()
    bars = ax.barh(range(len(rules)), [counts[key] for key in rules], height=0.66, color="#447B9C")
    ax.set_yticks(range(len(rules)), [f"{key}   {names[key]}" for key in rules], fontsize=10)
    ax.invert_yaxis()
    ax.margins(y=0.01, x=0.12)
    ax.bar_label(bars, padding=4, fontsize=10)
    ax.xaxis.set_major_locator(MaxNLocator(integer=True, nbins=6))
    ax.set_xlabel(f"Selected cases per rule ({len(selection)} cases in total)")
    ax.grid(axis="x")
    return fig

def verdict_distribution(verdicts, observed):
    """Stack absolute verdict counts by source suite and label small segments outside."""
    index = {r["case_id"]: r["source_suite"] for r in read_csv(BASIC / "test_cases_index.csv")}
    counts = Counter((index[key], verdict) for key, verdict in verdicts.items())
    suites = sorted({suite for suite, _ in counts})
    unknown = set(verdicts.values()) - VERDICTS.keys()
    if unknown:
        raise ValueError(f"Unknown verdicts: {unknown}")
    fig = Figure(figsize=(8.4, 4.9), layout="constrained")
    ax = fig.subplots()
    totals = [0] * len(suites)
    for j, (code, (label, color)) in enumerate(VERDICTS.items()):
        values = [counts[suite, code] for suite in suites]
        ax.bar(suites, values, bottom=totals, width=0.58, color=color, label=f"{label} ({sum(values)})")
        for i, count in enumerate(values):
            if count:
                offset = (0.36 if j % 2 == 0 else -0.36) if count < 4 else 0
                ax.text(i + offset, totals[i] + count / 2, str(count), ha="center", va="center", weight="bold")
                totals[i] += count
    ax.set_xticks(range(len(suites)), [f"{s}\n(n = {n})" for s, n in zip(suites, totals)])
    ax.set_xlim(-0.55, len(suites) - 0.45)
    ax.set_ylabel("Number of cases")
    ax.set_title("Recorded verdicts" if observed else "Expected verdicts", loc="left", weight="bold")
    ax.yaxis.set_major_locator(MaxNLocator(integer=True, nbins=7))
    ax.grid(axis="y")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.13), frameon=False, ncol=3)
    return fig

def main():
    """Write graphs to PDF files based on the prototype selection and a stored-result report."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, help="Complete stored-result JSON report")
    args = parser.parse_args()
    mpl.rcParams.update({"pdf.fonttype": 42, "font.size": 11, "text.color": INK,
                         "axes.labelcolor": INK, "axes.axisbelow": True, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.edgecolor": "#A0B2BD", "grid.color": "#DFE7EC",
                         "xtick.color": INK, "ytick.color": INK, "ytick.major.size": 0})
    try:
        selection = read_csv(BASIC / "prototype_selection.csv")
        verdicts = read_verdicts(selection, args.report)
        coverage = rule_coverage(selection)
        distribution = verdict_distribution(verdicts, args.report is not None)
        OUTPUT.mkdir(parents=True, exist_ok=True)
        for name, figure in [("rule_coverage", coverage), ("verdict_distribution", distribution)]:
            path = OUTPUT / f"{name}.pdf"
            figure.savefig(path, pad_inches=0.05, bbox_inches="tight")
            print(path)
    except (OSError, KeyError, ValueError) as error:
        parser.error(str(error))

if __name__ == "__main__":
    main()
