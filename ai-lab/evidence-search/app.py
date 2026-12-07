"""Rank passages with BM25 and return passage IDs alongside scores."""

import math
import re
from collections import Counter


def tokens(text):
    return re.findall(r"\w+", text.casefold())


def run(data):
    documents = data["documents"]
    terms = set(tokens(data["query"]))
    counts = [Counter(tokens(doc["text"])) for doc in documents]
    average = sum(map(lambda count: sum(count.values()), counts)) / max(1, len(counts))
    if not average:
        return []
    frequencies = {term: sum(term in count for count in counts) for term in terms}
    hits = []
    for document, count in zip(documents, counts):
        length_norm = 1.2 * (0.25 + 0.75 * sum(count.values()) / average)
        score = sum(
            math.log1p((len(counts) - frequencies[term] + 0.5) / (frequencies[term] + 0.5))
            * (count[term] * 2.2) / (count[term] + length_norm)
            for term in sorted(terms) if count[term]
        )
        if score:
            hits.append({"id": document["id"], "score": round(score, 6)})
    limit = data.get("limit", 5)
    if limit < 0:
        raise ValueError("limit must be nonnegative")
    return sorted(hits, key=lambda hit: (-hit["score"], hit["id"]))[:limit]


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
