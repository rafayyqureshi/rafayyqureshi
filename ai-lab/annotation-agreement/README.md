# Annotation Agreement

Calculate two-rater Cohen kappa and review label disagreements.

## Run locally

Requires Python 3.10 or newer. Run from this project folder.

```sh
python app.py
python app.py example.json
python -m unittest -v
```

Use [example.json](example.json) as the input schema reference. It contains synthetic demonstration data. The CLI writes machine-readable JSON to standard output.

## Scope

A null kappa indicates a degenerate expected agreement of one. Use the confusion counts to inspect class imbalance.
