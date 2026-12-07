"""Rerank candidates using maximal marginal relevance with cached embeddings."""

import math


def run(data):
    weight, k = data.get("weight", 0.6), data.get("k", 3)
    candidates = data["candidates"]
    if not 0 <= weight <= 1 or k < 1:
        raise ValueError("invalid weight or k")
    dimensions = {len(item["embedding"]) for item in candidates}
    if len(dimensions) > 1:
        raise ValueError("embeddings need identical dimensions")
    pool = {}
    for item in candidates:
        vector = item["embedding"]
        norm = math.hypot(*vector)
        relevance = item["relevance"]
        if not math.isfinite(norm) or norm == 0 or not 0 <= relevance <= 1:
            raise ValueError("each candidate needs a finite nonzero embedding and normalized relevance")
        if item["id"] in pool:
            raise ValueError("candidate IDs must be unique")
        pool[item["id"]] = (relevance, [value / norm for value in vector])
    selection = []
    penalty = dict.fromkeys(pool, 0.0)
    while pool and len(selection) < k:
        scores = {item: weight * relevance - (1 - weight) * penalty[item]
                  for item, (relevance, _) in pool.items()}
        chosen = min(pool, key=lambda item: (-scores[item], item))
        _, vector = pool.pop(chosen)
        selection.append({"id": chosen, "score": scores[chosen]})
        for item, (_, other) in pool.items():
            similarity = math.fsum(a * b for a, b in zip(vector, other))
            penalty[item] = max(penalty[item], similarity)
    return selection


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
