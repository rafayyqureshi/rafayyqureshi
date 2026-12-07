# Record Linker

Find similar names with Unicode normalization and trigram similarity.

## Run locally

Requires Python 3.10 or newer. Run from this project folder.

```sh
python app.py
python app.py example.json
python -m unittest -v
```

Use [example.json](example.json) as the input schema reference. It contains synthetic demonstration data. The CLI writes machine-readable JSON to standard output.

## Scope

Similarity provides review candidates. Short names and transliterations may need additional matching rules.
