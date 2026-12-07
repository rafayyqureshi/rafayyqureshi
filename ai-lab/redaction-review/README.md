# Redaction Review

Detect candidate email addresses and phone-like strings before annotation.

## Run locally

Requires Python 3.10 or newer. Run from this project folder.

```sh
python app.py
python app.py example.json
python -m unittest -v
```

Use [example.json](example.json) as the input schema reference. It contains synthetic demonstration data. The CLI writes machine-readable JSON to standard output.

## Scope

Pattern-based redaction misses formats and can redact unrelated numbers. Review output before sharing personal material.
