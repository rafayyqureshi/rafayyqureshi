"""Find similar names with Unicode normalization and trigram similarity."""

import unicodedata


def grams(text):
    text = unicodedata.normalize("NFKC", text).casefold()
    text = " ".join("".join(c if c.isalnum() else " " for c in text).split())
    if not text:
        return set()
    padded = f"  {text}  "
    return {padded[index:index + 3] for index in range(len(padded) - 2)}


def run(data):
    reference = grams(data["query"])
    if not reference:
        raise ValueError("query needs letters or digits")
    threshold = data.get("threshold", 0.4)
    if not 0 <= threshold <= 1:
        raise ValueError("threshold must be between 0 and 1")
    results = []
    for row in data["records"]:
        candidate = grams(row["name"])
        score = len(reference & candidate) / len(reference | candidate)
        if candidate and score >= threshold:
            results.append({"id": row["id"], "score": score})
    return sorted(results, key=lambda row: (-row["score"], row["id"]))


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
