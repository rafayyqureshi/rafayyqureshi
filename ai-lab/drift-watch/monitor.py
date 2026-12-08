"""Compare numeric features in two CSV exports and write an atomic drift report."""
import argparse
import csv
import json
import math
import os
import sys
import tempfile
from bisect import bisect_right
from collections import Counter
from pathlib import Path

from app import score_counts


def validate(config):
    features = config["features"]
    if not isinstance(features, dict) or not features:
        raise ValueError("provide a nonempty features object")
    for name, edges in features.items():
        if not name or not isinstance(edges, list) or not edges:
            raise ValueError(f"{name!r}: supply at least one bin boundary")
        if not all(type(x) in (int, float) and math.isfinite(x) for x in edges) or edges != sorted(set(edges)):
            raise ValueError(f"{name}: boundaries must be finite and strictly increasing")
    for key in ("psi_threshold", "missing_increase"):
        value = config[key]
        if type(value) not in (int, float) or not math.isfinite(value) or value <= 0:
            raise ValueError(f"{key} must be finite and positive")
    if config["missing_increase"] > 1:
        raise ValueError("missing_increase must be at most one")
    if type(config["min_present"]) is not int or config["min_present"] < 1:
        raise ValueError("min_present must be a positive integer")


def scan(path, features):
    histograms = {name: Counter() for name in features}
    rows = 0
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source, strict=True)
        header = next(reader, [])
        if len(header) != len(set(header)) or set(features) - set(header):
            raise ValueError(f"{path}: missing required or duplicate headers")
        columns = [(header.index(name), name, edges) for name, edges in features.items()]
        for record in reader:
            if len(record) != len(header):
                raise ValueError(f"{path}:{reader.line_num}: wrong field count")
            rows += 1
            for index, name, edges in columns:
                raw = record[index].strip()
                if not raw:
                    continue
                try:
                    number = float(raw)
                    if not math.isfinite(number):
                        raise ValueError()
                except ValueError:
                    raise ValueError(f"{path}:{reader.line_num}: invalid numeric value in {name}") from None
                histograms[name][bisect_right(edges, number)] += 1
    if not rows:
        raise ValueError(f"{path}: empty data window")
    return rows, histograms


def compare(config, baseline, current):
    validate(config)
    features = config["features"]
    before, first = scan(baseline, features)
    after, second = scan(current, features)
    findings = {}
    for name, edges in features.items():
        n, m = first[name].total(), second[name].total()
        missing_before, missing_after = (before - n) / before, (after - m) / after
        actions = []
        if missing_after - missing_before >= config["missing_increase"]:
            actions.append("Inspect upstream collection for missing values.")
        psi = driver = None
        if min(n, m) < config["min_present"]:
            actions.append("Collect more nonmissing observations before interpreting PSI.")
        else:
            result = score_counts(first[name], second[name], n, m, len(edges) + 1)
            psi = result["psi"]
            if psi >= config["psi_threshold"]:
                index = max(result["buckets"], key=lambda row: row["psi"])["bucket"]
                driver = {"lower_inclusive": edges[index - 1] if index else None,
                          "upper_exclusive": edges[index] if index < len(edges) else None,
                          "baseline_count": first[name][index], "current_count": second[name][index],
                          "baseline_share_present": first[name][index] / n,
                          "current_share_present": second[name][index] / m}
                actions.append("Inspect records in the highest-contributing range.")
        findings[name] = {"psi": psi, "driver": driver, "baseline_present": n, "current_present": m,
                          "baseline_missing_rate": missing_before, "current_missing_rate": missing_after,
                          "actions": actions}
    return {"schema_version": 1, "review_required": any(row["actions"] for row in findings.values()),
            "baseline_rows": before, "current_rows": after, "policy": config, "features": findings}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("config", "baseline", "current", "report"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    temporary = None
    try:
        if args.report.resolve() in {p.resolve() for p in (args.config, args.baseline, args.current)}:
            raise ValueError("report must be separate from input files")
        result = compare(json.loads(args.config.read_text()), args.baseline, args.current)
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=args.report.parent,
                                         delete=False) as target:
            temporary = Path(target.name)
            json.dump(result, target, indent=2, allow_nan=False)
            target.write("\n")
        os.replace(temporary, args.report)
        return 2 if result["review_required"] else 0
    except (ValueError, TypeError, KeyError, OSError, csv.Error, OverflowError) as exc:
        print(f"monitor: {exc}", file=sys.stderr)
        return 1
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


if __name__ == "__main__":
    sys.exit(main())
