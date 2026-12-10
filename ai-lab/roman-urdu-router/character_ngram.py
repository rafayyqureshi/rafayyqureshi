"""Compare word and character n-gram Naive Bayes on the fixed ticket fixture."""
import argparse
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

from app import fit as fit_words, tokens
from benchmark import load_tickets, metrics


def features(text):
    """Word-boundary trigrams and four-grams; no cross-word features."""
    for word in tokens(text):
        bounded = '^' + word + '$'
        for n in (3, 4):
            for start in range(len(bounded) - n + 1):
                yield bounded[start:start + n]


def fit_characters(training):
    documents = Counter()
    counts = defaultdict(Counter)
    for row in training:
        documents[row['label']] += 1
        counts[row['label']].update(features(row['text']))
    if not documents:
        raise ValueError('training data is empty')
    vocabulary = set().union(*(set(c) for c in counts.values()))
    if not vocabulary:
        raise ValueError('training has no character features')
    labels = sorted(documents)
    total_docs = sum(documents.values())
    denominators = {label: sum(counts[label].values()) + len(vocabulary) for label in labels}

    def predict(text):
        observed = Counter(g for g in features(text) if g in vocabulary)
        scores = {label: math.log(documents[label] / total_docs) + sum(
            frequency * math.log((counts[label][g] + 1) / denominators[label])
            for g, frequency in sorted(observed.items())) for label in labels}
        peak = max(scores.values())
        weights = {label: math.exp(score - peak) for label, score in scores.items()}
        normalizer = sum(weights.values())
        return {'label': min(labels, key=lambda label: (-scores[label], label)),
                'known_ngrams': sum(observed.values()),
                'probabilities': {label: weights[label] / normalizer for label in labels}}
    return predict


def evaluate(training, test):
    labels = sorted({row['label'] for row in training})
    actual = [row['label'] for row in test]
    word_model = fit_words(training)
    char_model = fit_characters(training)
    word = [word_model(row['text'])['label'] for row in test]
    char = [char_model(row['text'])['label'] for row in test]
    return {
        'training_tickets': len(training), 'test_tickets': len(test),
        'word_naive_bayes': metrics(actual, word, labels),
        'character_naive_bayes': metrics(actual, char, labels),
        'changed_predictions': [
            {'text': row['text'], 'expected': row['label'], 'word': w, 'character': c}
            for row, w, c in zip(test, word, char, strict=True) if w != c],
        'limitations': 'Exploratory comparison on a previously inspected synthetic split; not independent validation.',
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tickets', type=Path, nargs='?', default=Path(__file__).with_name('tickets.tsv'))
    args = parser.parse_args()
    try:
        training, test = load_tickets(args.tickets)
        print(json.dumps(evaluate(training, test), indent=2, ensure_ascii=False, allow_nan=False))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
