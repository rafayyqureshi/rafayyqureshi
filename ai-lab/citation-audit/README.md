# Citation Audit

Verify that supplied quotes appear in their cited source passages.

## Run locally

Requires Python 3.10 or newer. Run from this project folder.

```sh
python app.py
python app.py example.json
python -m unittest -v
```

Use [example.json](example.json) as the input schema reference. It contains synthetic demonstration data. The CLI writes machine-readable JSON to standard output.

## Scope

Exact normalization covers whitespace and Unicode composition. This audit does not measure whether a passage entails a claim.
