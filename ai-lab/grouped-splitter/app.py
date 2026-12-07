"""Assign entire groups to a reproducible train-test split to reduce leakage."""

from hashlib import sha256


def run(data):
    fraction = data.get("test_fraction", 0.2)
    if not 0 <= fraction <= 1:
        raise ValueError("test_fraction must be between 0 and 1")
    seed = str(data.get("seed", "split-v1"))
    boundary = int(fraction * (1 << 256))
    split = {"train": [], "test": []}
    ids = set()
    for row in data["records"]:
        identifier = row["id"]
        if identifier in ids:
            raise ValueError("record IDs must be unique")
        ids.add(identifier)
        payload = f"{len(seed)}:{seed}{row['group']}".encode()
        digest = int.from_bytes(sha256(payload).digest(), "big")
        split["test" if digest < boundary else "train"].append(identifier)
    return split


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
