# Drift Watch

Compute population stability index across explicit feature bins.

## Run locally

Requires Python 3.10 or newer. Run from this project folder.

```sh
python app.py
python app.py example.json
python -m unittest -v
```

Use [example.json](example.json) as the input schema reference. It contains synthetic demonstration data. The CLI writes machine-readable JSON to standard output.

## Scope

Bin boundaries and smoothing affect PSI. Compare against a meaningful baseline and verify alert thresholds on past data.

## Compare two model telemetry exports

From this directory, compare a reference CSV to a later CSV. The bundled example contains 100 **synthetic** inference records in each window.

```sh
python monitor.py sample/policy.json sample/baseline.csv sample/current.csv report.json
```

Exit 0 means all checks passed, exit 2 means the report was written and at least one feature needs review, and exit 1 indicates a processing failure. The output directory must already exist. Each successful comparison atomically replaces the report. On invalid input the previous report stays available, so consumers should check the exit status before reading it.

In this example the share of requests taking at least 250 ms rises from 10% to 45%. That range contributes the most to latency PSI (overall 0.804). Confidence is missing in 20% of the current rows, up from zero. The two findings point to different investigations: inspect slow requests and check confidence collection upstream. To reproduce a stable run, use the baseline file for both arguments.

### Input and policy

Use UTF-8 CSVs with unique headers and named numeric columns. Columns may move between exports. Blank numeric cells count as missing; malformed numbers, infinity and NaN fail with a file and line number. Each file represents one window chosen by the caller.

Set numeric boundaries and alert thresholds in [the policy](sample/policy.json). A value exactly on a boundary belongs to the upper bin. PSI uses a half-count per bin and only present observations. Below the minimum present count the report withholds PSI and requests more data. Missingness is checked independently using the absolute increase in the fraction of rows missing a value.

The scanner holds one row and per-feature bucket counts in memory. Reports include the policy, sample sizes and the largest contributor for alerted features. Fixed bins allow repeatable comparison but can hide changes within a bin. The bundled thresholds illustrate a policy; calibrate them on historical windows for your workload. A drift alert identifies a distribution change; establishing a cause or impact on model accuracy requires further evidence.
