# Context Packer

Select the highest-value combination of passages under a supplied token budget.

## Run locally

Requires Python 3.10 or newer. Run from this project folder.

```sh
python app.py
python app.py example.json
python -m unittest -v
```

Use [example.json](example.json) as the input schema reference. It contains synthetic demonstration data. The CLI writes machine-readable JSON to standard output.

## Scope

This is exact 0/1 knapsack. Each passage needs an externally measured token count, and the budget is capped at 50,000 to bound computation.
