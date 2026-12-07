"""Backtest a seasonal-naive forecaster and predict the next periods."""

import math
from statistics import mean


def run(data):
    series = data["series"]
    period, horizon = data["period"], data.get("horizon", 1)
    if not 1 <= period < len(series) or not 1 <= horizon <= 10_000:
        raise ValueError("need at least one backtest observation and a valid horizon")
    if not all(map(math.isfinite, series)):
        raise ValueError("series values must be finite")
    errors = [series[i] - series[i - period] for i in range(period, len(series))]
    seasonal = series[-period:]
    return {"mae": mean(map(abs, errors)), "bias": mean(errors),
            "backtest_observations": len(errors),
            "forecast": [seasonal[index % period] for index in range(horizon)]}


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
