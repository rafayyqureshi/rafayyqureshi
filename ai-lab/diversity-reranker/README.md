# Diversity Reranker

Rerank candidates using maximal marginal relevance with cached embeddings.

## Run locally

Requires Python 3.10 or newer. Run from this project folder.

```sh
python app.py
python app.py example.json
python -m unittest -v
```

Use [example.json](example.json) as the input schema reference. It contains synthetic demonstration data. The CLI writes machine-readable JSON to standard output.

## Scope

Diversity depends on embedding quality. Candidate relevance must be normalized to the interval from zero to one.
