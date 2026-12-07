"""Calculate binary Brier score and expected calibration error by confidence bin."""

def run(data):
    count = data.get("bins", 10)
    rows = data["predictions"]
    if not rows or not 1 <= count <= 100:
        raise ValueError("provide predictions and 1 to 100 bins")
    buckets = [[] for _ in range(count)]
    for row in rows:
        probability, label = row["probability"], row["label"]
        if not 0 <= probability <= 1 or label not in (0, 1):
            raise ValueError("expected probability in [0, 1] and binary label")
        buckets[min(int(probability * count), count - 1)].append((probability, label))
    details = []
    for index, bucket in enumerate(buckets):
        if bucket:
            n = len(bucket)
            details.append({"bin": index, "count": n,
                            "confidence": sum(p for p, _ in bucket) / n,
                            "observed_rate": sum(y for _, y in bucket) / n})
    return {"brier": sum((r["probability"] - r["label"]) ** 2 for r in rows) / len(rows),
            "ece": sum(d["count"] * abs(d["confidence"] - d["observed_rate"]) for d in details) / len(rows),
            "bins": details}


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
