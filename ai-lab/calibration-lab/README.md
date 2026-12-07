# Calibration Lab

Calculate binary Brier score and expected calibration error by confidence bin.

## Run locally

Requires Python 3.10 or newer. Run from this project folder.

```sh
python app.py
python app.py example.json
python -m unittest -v
```

Use [example.json](example.json) as the input schema reference. It contains synthetic demonstration data. The CLI writes machine-readable JSON to standard output.

## Scope

Calibration estimates are sensitive to bin count and sample size. Use held-out labeled examples.
