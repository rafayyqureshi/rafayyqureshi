# Evidence Search

Rank passages with BM25 and return passage IDs alongside scores.

## Run locally

Requires Python 3.10 or newer. Run from this project folder.

```sh
python app.py
python app.py example.json
python -m unittest -v
```

Use [example.json](example.json) as the input schema reference. It contains synthetic demonstration data. The CLI writes machine-readable JSON to standard output.

## Scope

Lexical ranking favors shared terms. It does not infer synonyms or generate an answer.
