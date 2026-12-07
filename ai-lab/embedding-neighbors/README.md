# Embedding Neighbors

Rank precomputed embedding vectors with exact cosine similarity.

## Run locally

Requires Python 3.10 or newer. Run from this project folder.

```sh
python app.py
python app.py example.json
python -m unittest -v
```

Use [example.json](example.json) as the input schema reference. It contains synthetic demonstration data. The CLI writes machine-readable JSON to standard output.

## Scope

Embeddings must come from the same model. This reference implementation scans the entire input corpus.
