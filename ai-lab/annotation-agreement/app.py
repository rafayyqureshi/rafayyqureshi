"""Calculate two-rater Cohen kappa and review label disagreements."""

from collections import Counter


def run(data):
    first, second = data["first"], data["second"]
    if not first or len(first) != len(second):
        raise ValueError("annotation arrays need the same nonzero length")
    total = len(first)
    left, right = Counter(first), Counter(second)
    pairs = Counter(zip(first, second))
    matched = sum(count for (a, b), count in pairs.items() if a == b)
    expected_numerator = sum(count * right[label] for label, count in left.items())
    denominator = total * total - expected_numerator
    kappa = (matched * total - expected_numerator) / denominator if denominator else None
    return {"agreement": matched / total, "kappa": kappa,
            "confusion": [{"first": a, "second": b, "count": count}
                          for (a, b), count in sorted(pairs.items())]}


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
