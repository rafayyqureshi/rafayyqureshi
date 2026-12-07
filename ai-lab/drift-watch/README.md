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
