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

## Triage an inbox

From this folder, run the batch command with Python 3.10 or newer.

```sh
python triage.py challenge.jsonl decisions.jsonl
python evaluate_triage.py
python -m unittest -v
```

Supply one JSON object per line with a unique string `id` and nonempty `text`. The included [synthetic inbox](challenge.jsonl) also carries expected decisions for evaluation. The triage command ignores that field. Join decisions to your inbox by ID. Each line names the assigned queue or requests human review, gives the reason codes, and lists the two leading queues. A malformed record or repeated ID fails the batch with a line number and preserves any previous output. Correct the inbox and rerun the same command.

The model fits once per batch on the training rows. The review policy checks vocabulary coverage, the leading model score and its margin over the runner-up. For messages with explicit clause separators, conflicting high-scoring clauses trigger review even when the whole message favors one queue. These fixed heuristics trade routing volume for fewer automatic errors. Implicit mixed intents and unfamiliar spellings can still slip through.

| Synthetic evaluation | Automatic assignments | Correct automatic assignments | Human review |
| --- | ---: | ---: | ---: |
| Existing held-out single-intent set | 11 / 24 | 10 / 11 | 13 |
| New challenge with 4 single-intent, 4 vague and 4 mixed tickets | 4 / 12 | 4 / 4 | 8 |

The policy deferred all eight review-required challenge cases. Both sets are small and hand-written. The challenge deliberately exercises the published rules. Measure review workload and errors on an independently labeled support inbox before setting operating thresholds. [Per-ticket evaluation results](triage-results.json)
