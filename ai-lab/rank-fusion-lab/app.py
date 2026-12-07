"""Merge multiple search result lists with weighted reciprocal rank fusion."""

from collections import defaultdict


def run(data):
    rankings = data["rankings"]
    offset = data.get("offset", 60)
    if offset < 0:
        raise ValueError("offset must be nonnegative")
    scores = defaultdict(float)
    for ranking in rankings:
        weight = ranking.get("weight", 1)
        ids = ranking["ids"]
        if weight <= 0 or len(ids) != len(set(ids)):
            raise ValueError("each ranking needs positive weight and unique IDs")
        for rank, item in enumerate(ids, start=1):
            scores[item] += weight / (offset + rank)
    return [{"id": item, "score": round(scores[item], 8)}
            for item in sorted(scores, key=lambda item: (-scores[item], item))]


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
