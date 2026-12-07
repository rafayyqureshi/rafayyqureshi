"""Pick an operating threshold for scored predictions using asymmetric error costs."""

import math


def run(data):
    rows = data["predictions"]
    fp_cost, fn_cost = data.get("fp_cost", 1), data.get("fn_cost", 1)
    if not rows or not all(math.isfinite(c) and c >= 0 for c in (fp_cost, fn_cost)):
        raise ValueError("provide predictions and nonnegative finite costs")
    groups = {}
    positives = 0
    for row in rows:
        score, label = row["score"], row["label"]
        if not math.isfinite(score) or label not in (0, 1):
            raise ValueError("expected a finite score and binary label")
        counts = groups.setdefault(score, [0, 0])
        counts[label] += 1
        positives += label
    fp, fn = 0, positives
    best = {"threshold": None, "cost": fn * fn_cost, "fp": fp, "fn": fn}
    for score in sorted(groups, reverse=True):
        negatives, detected = groups[score]
        fp += negatives
        fn -= detected
        cost = fp * fp_cost + fn * fn_cost
        if cost < best["cost"]:
            best = {"threshold": score, "cost": cost, "fp": fp, "fn": fn}
    return best


if __name__ == "__main__":
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, nargs="?", default=Path(__file__).with_name("example.json"))
    args = parser.parse_args()
    try:
        result = run(json.loads(args.input.read_text(encoding="utf-8")))
    except (OSError, ValueError, KeyError, TypeError, IndexError, OverflowError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
