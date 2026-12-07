"""Flag time-series outliers with a rolling median and median absolute deviation."""

import math
from statistics import median


def run(data):
    series = data["series"]
    window = data.get("window", 5)
    threshold = data.get("threshold", 3.5)
    minimum = data.get("minimum_delta", 0)
    if not 3 <= window <= len(series) or not math.isfinite(threshold) or threshold <= 0:
        raise ValueError("invalid window or threshold")
    if not all(map(math.isfinite, [*series, minimum])) or minimum < 0:
        raise ValueError("values must be finite and minimum_delta nonnegative")
    alarms = []
    for index in range(window, len(series)):
        history = series[index - window:index]
        center = median(history)
        spread = median(abs(value - center) for value in history)
        delta = abs(series[index] - center)
        score = 0.67448975 * delta / spread if spread else None
        if delta >= minimum and (score >= threshold if score is not None else delta > 0):
            alarms.append({"index": index, "value": series[index], "median": center, "score": score})
    return alarms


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
