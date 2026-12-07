# Rank Fusion Lab

Merge multiple search result lists with weighted reciprocal rank fusion.

## Run locally

Requires Python 3.10 or newer. Run from this project folder.

```sh
python app.py
python app.py example.json
python -m unittest -v
```

Use [example.json](example.json) as the input schema reference. It contains synthetic demonstration data. The CLI writes machine-readable JSON to standard output.

## Scope

Fusion ignores each retriever's raw score and expects ranking lists with unique identifiers.
