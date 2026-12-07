# Roman Urdu Router

Learn support-ticket intents with a multinomial Naive Bayes classifier.

## Run locally

Requires Python 3.10 or newer. Run from this project folder.

```sh
python app.py
python app.py example.json
python -m unittest -v
```

Use [example.json](example.json) as the input schema reference. It contains synthetic demonstration data. The CLI writes machine-readable JSON to standard output.

## Scope

The example uses a small synthetic training set. Scores are relative probabilities from the fitted model and need real validation.
