"""Benchmark Roman Urdu support intent classification on fixed train/test splits."""

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

from app import run, tokens


def load_tickets(path):
    """Read TSV fixtures and reject identical normalized texts across either split."""
    splits = defaultdict(list)
    seen = set()
    with path.open(encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source, delimiter="\t")
        if reader.fieldnames != ["split", "label", "text"]:
            raise ValueError("expected columns split, label, text")
        for line, row in enumerate(reader, start=2):
            split, label, text = row["split"], row["label"], row["text"]
            if split not in ("train", "test") or not label or not text or None in row:
                raise ValueError(f"invalid ticket on line {line}")
            key = tuple(tokens(text))
            if not key or key in seen:
                raise ValueError(f"empty or duplicate normalized text on line {line}")
            seen.add(key)
            splits[split].append({"label": label, "text": text})
    if not splits["train"] or not splits["test"]:
        raise ValueError("training and test splits must both have tickets")
    if {row["label"] for row in splits["test"]} - {row["label"] for row in splits["train"]}:
        raise ValueError("test labels must exist in training")
    return splits["train"], splits["test"]


def metrics(actual, predicted, labels):
    confusion = {label: dict.fromkeys(labels, 0) for label in labels}
    for expected, chosen in zip(actual, predicted, strict=True):
        confusion[expected][chosen] += 1
    per_label = {}
    for label in labels:
        correct = confusion[label][label]
        support = sum(confusion[label].values())
        chosen = sum(row[label] for row in confusion.values())
        per_label[label] = {
            "support": support,
            "precision": correct / chosen if chosen else 0.0,
            "recall": correct / support if support else 0.0,
            "f1": 2 * correct / (chosen + support) if chosen + support else 0.0,
        }
    return {
        "accuracy": sum(confusion[label][label] for label in labels) / len(actual),
        "macro_f1": mean(row["f1"] for row in per_label.values()),
        "per_label": per_label,
        "confusion": confusion,
    }


def evaluate(training, test):
    counts = Counter(row["label"] for row in training)
    majority = min(counts, key=lambda label: (-counts[label], label))
    labels = sorted(counts)
    actual = [row["label"] for row in test]
    outcomes = [run({"training": training, "text": row["text"]}) for row in test]
    predicted = [row["label"] for row in outcomes]
    return {
        "training_tickets": len(training),
        "test_tickets": len(test),
        "majority_label": majority,
        "majority_baseline": metrics(actual, [majority] * len(test), labels),
        "naive_bayes": metrics(actual, predicted, labels),
        "errors": [
            {"text": row["text"], "expected": row["label"],
             "predicted": result["label"], "known_tokens": result["known_tokens"]}
            for row, result in zip(test, outcomes, strict=True)
            if row["label"] != result["label"]
        ],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tickets", type=Path, nargs="?", default=Path(__file__).with_name("tickets.tsv"))
    args = parser.parse_args()
    try:
        train, test = load_tickets(args.tickets)
        print(json.dumps(evaluate(train, test), indent=2, ensure_ascii=False, allow_nan=False))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
