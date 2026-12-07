# Retrieval Scorecard

Measure recall, reciprocal rank and normalized discounted cumulative gain at k.

## Run locally

Requires Python 3.10 or newer. Run from this project folder.

```sh
python app.py
python app.py example.json
python -m unittest -v
```

Use [example.json](example.json) as the input schema reference. It contains synthetic demonstration data. The CLI writes machine-readable JSON to standard output.

## Scope

Relevance is binary. Queries with empty relevance sets contribute zero to the macro average.
