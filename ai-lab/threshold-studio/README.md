# Threshold Studio

Pick an operating threshold for scored predictions using asymmetric error costs.

## Run locally

Requires Python 3.10 or newer. Run from this project folder.

```sh
python app.py
python app.py example.json
python -m unittest -v
```

Use [example.json](example.json) as the input schema reference. It contains synthetic demonstration data. The CLI writes machine-readable JSON to standard output.

## Scope

Optimize on a validation set and report the selected threshold on separate test data. A null threshold represents predicting all negatives.
