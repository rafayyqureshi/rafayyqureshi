import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from app import run
from monitor import compare

ROOT = Path(__file__).resolve().parent
SAMPLE = ROOT / "sample"


class MonitorTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.report = self.folder / "report.json"

    def cli(self, current, report=None):
        return subprocess.run(
            [sys.executable, str(ROOT / "monitor.py"), str(SAMPLE / "policy.json"),
             str(SAMPLE / "baseline.csv"), str(current), str(report or self.report)],
            capture_output=True, text=True, cwd=self.folder)

    def test_workflow_and_recovery(self):
        self.assertEqual(self.cli(SAMPLE / "current.csv").returncode, 2)
        saved = self.report.read_bytes()
        features = json.loads(saved)["features"]
        self.assertEqual(features["latency_ms"]["driver"]["lower_inclusive"], 250)
        self.assertEqual(features["latency_ms"]["driver"]["current_count"], 45)
        self.assertEqual(features["confidence"]["current_missing_rate"], 0.2)
        self.assertEqual(len(features["confidence"]["actions"]), 1)
        invalid = self.folder / "broken.csv"
        invalid.write_text("latency_ms,confidence\n150,0.5\nNaN,0.6\n")
        failure = self.cli(invalid)
        self.assertEqual(failure.returncode, 1)
        self.assertIn(":3:", failure.stderr)
        self.assertEqual(self.report.read_bytes(), saved)
        self.assertEqual(self.cli(SAMPLE / "baseline.csv").returncode, 0)
        self.assertFalse(json.loads(self.report.read_text())["review_required"])

    def test_sparse_missing_window(self):
        current = self.folder / "sparse.csv"
        current.write_text("latency_ms,confidence\n100,\n")
        self.assertEqual(self.cli(current).returncode, 2)
        feature = json.loads(self.report.read_text())["features"]["confidence"]
        self.assertIsNone(feature["psi"])
        self.assertEqual(len(feature["actions"]), 2)

    def test_exact_boundaries_match_array_api(self):
        policy = {"features": {"x": [1, 2]}, "min_present": 1,
                  "missing_increase": 0.1, "psi_threshold": 0.1}
        baseline = self.folder / "first.csv"
        current = self.folder / "second.csv"
        baseline.write_text("x\n0\n1\n2\n")
        current.write_text("x\n2\n2\n2\n")
        feature = compare(policy, baseline, current)["features"]["x"]
        expected = run({"baseline": [0, 1, 2], "current": [2, 2, 2], "edges": [1, 2]})
        self.assertEqual(feature["psi"], expected["psi"])
        self.assertEqual(feature["driver"]["lower_inclusive"], 2)

    def test_reject_input_overwrite(self):
        current = self.folder / "in.csv"
        current.write_text("latency_ms,confidence\n100,1\n")
        original = current.read_bytes()
        self.assertEqual(self.cli(current, current).returncode, 1)
        self.assertEqual(current.read_bytes(), original)
