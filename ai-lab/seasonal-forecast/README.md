# Seasonal Forecast

Backtest a seasonal-naive forecaster and predict the next periods.

## Run locally

Requires Python 3.10 or newer. Run from this project folder.

```sh
python app.py
python app.py example.json
python -m unittest -v
```

Use [example.json](example.json) as the input schema reference. It contains synthetic demonstration data. The CLI writes machine-readable JSON to standard output.

## Scope

The baseline assumes the last observed seasonal cycle repeats. Irregular timestamps, trend and structural changes need additional handling.
