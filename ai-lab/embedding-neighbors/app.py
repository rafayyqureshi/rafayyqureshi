"""Rank precomputed embedding vectors with exact cosine similarity."""

import math


def unit(values):
    norm = math.hypot(*values)
    if not norm or not math.isfinite(norm):
        raise ValueError("vectors must have finite, nonzero norm")
    return [value / norm for value in values]


def run(data):
    query = unit(data["query"])
    results = []
    for item in data["vectors"]:
        vector = unit(item["vector"])
        if len(query) != len(vector):
            raise ValueError("vector dimensions differ")
        score = math.fsum(x * y for x, y in zip(query, vector))
        results.append({"id": item["id"], "score": max(-1, min(1, score))})
    k = data.get("k", 5)
    if k < 1:
        raise ValueError("k must be positive")
    return sorted(results, key=lambda row: (-row["score"], row["id"]))[:k]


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
