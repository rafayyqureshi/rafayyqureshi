"""Select the highest-value combination of passages under a supplied token budget."""

def run(data):
    budget = data["budget"]
    if not 0 <= budget <= 50_000:
        raise ValueError("budget must be between 0 and 50000")
    options = [(0, ())] * (budget + 1)
    passages = data["passages"]
    for index, passage in enumerate(passages):
        cost = passage["tokens"]
        if not isinstance(cost, int) or cost <= 0:
            raise ValueError("passage token cost must be a positive integer")
        for available in range(budget, cost - 1, -1):
            value, selected = options[available - cost]
            candidate = value + passage["value"]
            if candidate > options[available][0]:
                options[available] = candidate, (*selected, index)
    value, positions = options[-1]
    return {"value": value,
            "tokens": sum(passages[i]["tokens"] for i in positions),
            "ids": [passages[i]["id"] for i in positions]}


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
