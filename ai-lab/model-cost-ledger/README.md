# Model Cost Ledger

Calculate exact token charges by model and currency using user-provided prices.

## Run locally

Requires Python 3.10 or newer. Run from this project folder.

```sh
python app.py
python app.py example.json
python -m unittest -v
```

Use [example.json](example.json) as the input schema reference. It contains synthetic demonstration data. The CLI writes machine-readable JSON to standard output.

## Scope

The tool does not fetch pricing. Supply the rate card and usage for the reporting period.
