"""Optional Git metadata for reports."""
from pathlib import Path
import subprocess

PROJECT_ROOT = Path(__file__).resolve().parents[2]

def git_value(*args):
    """Run a Git command in the project root and return its output, or None if it fails."""
    if not (PROJECT_ROOT / ".git").exists():
        return None
    try:
        result = subprocess.run(["git", "-C", str(PROJECT_ROOT), *args], check=True,
                                capture_output=True, text=True, errors="replace", timeout=5)
    except (OSError, subprocess.SubprocessError):
        return None
    return result.stdout.strip()

def revision():
    """Return the current Git revision, or a message if unavailable."""
    if not (PROJECT_ROOT / ".git").exists():
        return "Unavailable: project is outside a Git repository"
    return git_value("rev-parse", "--verify", "HEAD") or "Unavailable: could not read Git HEAD"

def dirty():
    """Return True if the Git repository has uncommitted changes, False if clean, or None if unavailable."""
    status = git_value("status", "--porcelain")
    return None if status is None else bool(status)
