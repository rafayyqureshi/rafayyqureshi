"""Compute population stability index across explicit feature bins."""

from bisect import bisect_right
from collections import Counter
from math import isfinite, log


def run(data):
    edges = data["edges"]
    baseline, current = data["baseline"], data["current"]
    if not baseline or not current:
        raise ValueError("both windows need observations")
    if edges != sorted(set(edges)) or not all(map(isfinite, [*edges, *baseline, *current])):
        raise ValueError("edges must increase and all values must be finite")
    buckets = range(len(edges) + 1)
    first = Counter(bisect_right(edges, value) for value in baseline)
    second = Counter(bisect_right(edges, value) for value in current)
    rows = []
    for index in buckets:
        expected = (first[index] + 0.5) / (len(baseline) + 0.5 * len(buckets))
        observed = (second[index] + 0.5) / (len(current) + 0.5 * len(buckets))
        rows.append({"bucket": index, "expected": expected, "observed": observed,
                     "psi": (observed - expected) * log(observed / expected)})
    return {"psi": sum(row["psi"] for row in rows), "buckets": rows}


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
