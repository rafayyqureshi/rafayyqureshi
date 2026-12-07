import tempfile
import unittest
from pathlib import Path

from benchmark import evaluate, load_tickets, metrics


class BenchmarkTest(unittest.TestCase):
    def test_metrics_known_confusion(self):
        result = metrics(["a", "b", "b"], ["a", "a", "b"], ["a", "b"])
        self.assertAlmostEqual(result["accuracy"], 2 / 3)
        self.assertAlmostEqual(result["macro_f1"], 2 / 3)
        self.assertEqual(result["per_label"]["a"]["precision"], 0.5)
        self.assertEqual(result["per_label"]["b"]["recall"], 0.5)

    def test_duplicate_across_splits_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "tickets.tsv"
            path.write_text("split\tlabel\ttext\ntrain\ta\tOrder Aya\ntest\ta\torder aya!\n")
            with self.assertRaisesRegex(ValueError, "duplicate"):
                load_tickets(path)

    def test_published_split_and_baseline(self):
        training, test = load_tickets(Path(__file__).with_name("tickets.tsv"))
        result = evaluate(training, test)
        self.assertEqual((result["training_tickets"], result["test_tickets"]), (32, 24))
        self.assertEqual(result["majority_baseline"]["accuracy"], 0.25)
        self.assertEqual(sum(row["support"] for row in result["naive_bayes"]["per_label"].values()), 24)
