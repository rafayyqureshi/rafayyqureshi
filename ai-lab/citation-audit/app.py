"""Verify that supplied quotes appear in their cited source passages."""

import unicodedata


def normalize(text):
    return " ".join(unicodedata.normalize("NFC", text).split())


def run(data):
    sources = {key: normalize(text) for key, text in data["sources"].items()}
    results = []
    for citation in data["citations"]:
        source = citation["source"]
        quote = normalize(citation["quote"])
        if source not in sources:
            status = "missing_source"
        elif not quote:
            status = "empty_quote"
        elif quote not in sources[source]:
            status = "quote_not_found"
        else:
            status = "verified"
        results.append({"source": source, "status": status})
    return results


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
