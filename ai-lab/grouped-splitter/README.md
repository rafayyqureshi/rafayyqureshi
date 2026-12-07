# Grouped Splitter

Assign entire groups to a reproducible train-test split to reduce leakage.

## Run locally

Requires Python 3.10 or newer. Run from this project folder.

```sh
python app.py
python app.py example.json
python -m unittest -v
```

Use [example.json](example.json) as the input schema reference. It contains synthetic demonstration data. The CLI writes machine-readable JSON to standard output.

## Scope

Group hashing approximates the test fraction. Small datasets and large groups can skew the observed fraction.
