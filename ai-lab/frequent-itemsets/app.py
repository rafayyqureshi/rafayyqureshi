"""Mine frequent baskets with Apriori and compute confidence and lift for association rules."""

from itertools import combinations


def run(data):
    baskets = [set(basket) for basket in data["baskets"]]
    support = data.get("min_support", 0.2)
    size = data.get("max_size", 3)
    if not baskets or not 0 < support <= 1 or not 1 <= size <= 5:
        raise ValueError("provide baskets, positive support and max_size from 1 to 5")
    candidates = {(item,) for basket in baskets for item in basket}
    counts = {}
    for width in range(1, size + 1):
        if not candidates:
            break
        frequent = {}
        for candidate in sorted(candidates):
            items = set(candidate)
            count = sum(items <= basket for basket in baskets)
            if count / len(baskets) >= support:
                frequent[candidate] = count
        counts.update(frequent)
        if width == size:
            break
        candidates = {(*left, right[-1])
                      for left, right in combinations(frequent, 2)
                      if left[:-1] == right[:-1]
                      and all(tuple(subset) in frequent
                              for subset in combinations((*left, right[-1]), width))}
    rules = []
    for items, count in counts.items():
        if len(items) < 2:
            continue
        for target in items:
            source = tuple(item for item in items if item != target)
            confidence = count / counts[source]
            lift = confidence / (counts[(target,)] / len(baskets))
            rules.append({"if": list(source), "then": target, "confidence": confidence, "lift": lift})
    return {"itemsets": [{"items": list(items), "count": count} for items, count in counts.items()],
            "rules": sorted(rules, key=lambda row: (-row["lift"], row["if"], row["then"]))}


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
