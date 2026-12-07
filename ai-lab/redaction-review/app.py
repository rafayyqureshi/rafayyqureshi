"""Detect candidate email addresses and phone-like strings before annotation."""

import re


PATTERN = re.compile(
    r"(?P<email>[\w.+-]+@[\w-]+(?:\.[\w-]+)+)|"
    r"(?P<phone>(?<!\w)\+?\d(?:[ ().-]*\d){8,13}(?![\w().-]*\d))"
)


def run(data):
    text = data["text"]
    spans = [{"kind": match.lastgroup, "start": match.start(), "end": match.end()}
             for match in PATTERN.finditer(text)]
    redacted = PATTERN.sub(lambda match: f"[{match.lastgroup.upper()}]", text)
    return {"text": redacted, "spans": spans}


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
