"""Strict local research replay. Run from the repository root with the original inputs."""
from pathlib import Path
import sys
import pytest


class Coverage:
    def __init__(self):
        self.missing = []

    def pytest_runtest_logreport(self, report):
        if report.skipped:
            self.missing.append(report.nodeid)


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    if Path.cwd() != root:
        raise SystemExit("Run from the repository root.")
    sys.path[:0] = [str(root / "platform/backend"), str(root)]
    audit = Coverage()
    result = pytest.main([
        "-ra", "-q", "--durations=10", "platform/tests/test_consistency.py",
        "tests/test_phase4_quality_anomaly.py", "platform/tests/test_canonical_end_to_end.py"
    ], plugins=[audit])
    if audit.missing:
        print("Incomplete replay. Restore the original local inputs for these checks:")
        print(*audit.missing, sep="\n")
    sys.exit(result or int(bool(audit.missing)))
