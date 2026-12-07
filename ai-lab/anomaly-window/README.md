# Anomaly Window

Flag time-series outliers with a rolling median and median absolute deviation.

## Run locally

Requires Python 3.10 or newer. Run from this project folder.

```sh
python app.py
python app.py example.json
python -m unittest -v
```

Use [example.json](example.json) as the input schema reference. It contains synthetic demonstration data. The CLI writes machine-readable JSON to standard output.

## Scope

The baseline uses only prior samples. A zero-dispersion window flags nonzero deviations at or above the configured minimum.
