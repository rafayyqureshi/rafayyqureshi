"""Measure recall, reciprocal rank and normalized discounted cumulative gain at k."""

from math import log2
from statistics import mean


def run(data):
    k = data.get("k", 5)
    if k < 1:
        raise ValueError("k must be positive")
    rows = []
    for query in data["queries"]:
        relevant = set(query["relevant"])
        ranked = list(dict.fromkeys(query["ranked"]))[:k]
        hits = [i for i, item in enumerate(ranked, start=1) if item in relevant]
        ideal = sum(1 / log2(i + 1) for i in range(1, min(k, len(relevant)) + 1))
        rows.append({
            "recall": len(hits) / len(relevant) if relevant else 0,
            "mrr": 1 / hits[0] if hits else 0,
            "ndcg": sum(1 / log2(i + 1) for i in hits) / ideal if ideal else 0,
        })
    return {"queries": len(rows), "k": k, **{
        metric: mean(row[metric] for row in rows) if rows else 0
        for metric in ("recall", "mrr", "ndcg")
    }}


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
