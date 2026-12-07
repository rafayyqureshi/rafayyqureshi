# Roman Urdu Ticket Router

Route short Roman Urdu and English support messages to four queues: account, delivery, payment and refund. The classifier runs offline with Python's standard library.

## Quick start

Requires Python 3.10 or newer. Run from this project folder.

```sh
python app.py
python benchmark.py
python -m unittest -v
```

The example routes **mera paisa wapas karo** to **refund**. To try your own ticket, change the `text` field in a copy of [example.json](example.json), then pass the file to `python app.py your-file.json`.

## Evaluation

[tickets.tsv](tickets.tsv) contains 32 training tickets and 24 separate test tickets, with six test tickets per intent. All messages are hand-written synthetic fixtures. The benchmark rejects identical normalized tickets across the dataset. It reports per-intent precision, recall and F1, a confusion matrix, and misclassified examples. Raw results are in [results.json](results.json).

| Method | Correct | Accuracy | Macro-F1 |
| --- | ---: | ---: | ---: |
| Majority class (alphabetical tie-break) | 6/24 | 25.0% | 0.100 |
| Multinomial Naive Bayes | 19/24 | 79.2% | 0.792 |

## Design and trade-offs

The classifier case-folds and tokenizes tickets, scores the words seen during training with add-one smoothing, and returns the top intent and class probabilities. A word-level baseline is straightforward to run and inspect, but spelling variants and mixed intents expose its limits.

For example, **mera paisa waapis bhej do** was routed to **account** instead of **refund**, and **order confirm hai delivery date kya hai** was routed to **payment** instead of **delivery**. Character n-grams and a review queue for ambiguous messages are follow-up experiments. The synthetic set is small and balanced, so these scores are a reproducible comparison on this fixture, not an estimate of production performance. The class probabilities have not been calibrated.
