import json
import unittest
from pathlib import Path

from app import run


class ExampleTest(unittest.TestCase):
    def test_example(self):
        fixture = Path(__file__).with_name("example.json")
        result = run(json.loads(fixture.read_text(encoding="utf-8")))
        self.assertEqual((result["rules"][0]["then"], result["rules"][0]["lift"]), ("tea", 4 / 3))
