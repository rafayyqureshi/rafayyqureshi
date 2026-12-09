import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from app import fit
from benchmark import load_tickets
from triage import decide

ROOT = Path(__file__).resolve().parent


class TriageTests(unittest.TestCase):
    def test_conflicting_individually_strong_requests(self):
        training, _ = load_tickets(ROOT / "tickets.tsv")
        result = decide(fit(training), "parcel ki tracking chahiye aur password reset link expire ho gaya")
        self.assertIsNone(result["queue"])
        self.assertIn("competing_requests", result["reasons"])

    def test_unknown_vocabulary(self):
        training, _ = load_tickets(ROOT / "tickets.tsv")
        result = decide(fit(training), "xyzzy quux")
        self.assertIsNone(result["queue"])
        self.assertIn("limited_vocabulary", result["reasons"])

    def test_cli_failure_preserves_manifest_then_retry_replaces_it(self):
        with tempfile.TemporaryDirectory() as temp:
            inbox, manifest = Path(temp, "input"), Path(temp, "output")
            command = [sys.executable, str(ROOT / "triage.py"), str(inbox), str(manifest)]
            first = json.dumps({"id": "x", "text": "debit card checkout par decline hua"})
            inbox.write_text(first + "\n")
            subprocess.run(command, check=True)
            previous = manifest.read_bytes()
            self.assertEqual(json.loads(previous)["queue"], "payment")
            for bad in (first, "[invalid", '{"id":"z","text":null}'):
                inbox.write_text(first + "\n" + bad + "\n")
                failure = subprocess.run(command, capture_output=True, text=True)
                self.assertEqual(failure.returncode, 1)
                self.assertIn("inbox line 2", failure.stderr)
                self.assertEqual(manifest.read_bytes(), previous)
            inbox.write_text(first + '\n{"id":"y","text":"xyzzy"}\n')
            subprocess.run(command, check=True)
            records = [json.loads(line) for line in manifest.read_text().splitlines()]
            self.assertEqual([row["action"] for row in records], ["route", "review"])
