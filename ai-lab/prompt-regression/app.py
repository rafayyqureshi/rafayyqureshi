"""Check recorded model outputs against text and exact JSON expectations."""

import json


def run(data):
    failures = []
    for case in data["cases"]:
        output = case["output"]
        checks = []
        for term in case.get("contains", []):
            if term.casefold() not in output.casefold():
                checks.append(f"missing text: {term}")
        for term in case.get("excludes", []):
            if term.casefold() in output.casefold():
                checks.append(f"forbidden text: {term}")
        if "json" in case:
            try:
                actual = json.loads(output)
            except json.JSONDecodeError:
                checks.append("invalid JSON")
            else:
                if actual != case["json"]:
                    checks.append("JSON differs from expected value")
        if checks:
            failures.append({"id": case["id"], "reasons": checks})
    return {"passed": len(data["cases"]) - len(failures), "failures": failures}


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
