# Frequent Itemsets

Mine frequent baskets with Apriori and compute confidence and lift for association rules.

## Run locally

Requires Python 3.10 or newer. Run from this project folder.

```sh
python app.py
python app.py example.json
python -m unittest -v
```

Use [example.json](example.json) as the input schema reference. It contains synthetic demonstration data. The CLI writes machine-readable JSON to standard output.

## Scope

The example caps itemsets at size five. Association strength is descriptive and does not show causality.
