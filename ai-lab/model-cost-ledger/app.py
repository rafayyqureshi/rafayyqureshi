"""Calculate exact token charges by model and currency using user-provided prices."""

from decimal import Decimal
from collections import defaultdict


def run(data):
    prices = data["prices"]
    totals = defaultdict(Decimal)
    million = Decimal(1_000_000)
    for request in data["requests"]:
        model = request["model"]
        price = prices[model]
        charge = Decimal(0)
        for kind in ("input", "cached", "output"):
            count = request.get(kind, 0)
            rate = Decimal(str(price[kind]))
            if not isinstance(count, int) or count < 0 or not rate.is_finite() or rate < 0:
                raise ValueError("rates and integer token counts must be nonnegative")
            charge += count * rate / million
        totals[model, price["currency"]] += charge
    return [{"model": model, "currency": currency, "charge": format(amount, "f")}
            for (model, currency), amount in sorted(totals.items())]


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
