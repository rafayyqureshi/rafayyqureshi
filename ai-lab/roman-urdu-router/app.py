"""Learn support-ticket intents with a multinomial Naive Bayes classifier."""

import math
import re
from collections import Counter, defaultdict


def tokens(text):
    return re.findall(r"\w+", text.casefold())


def fit(training):
    classes = Counter()
    words = defaultdict(Counter)
    for example in training:
        label = example["label"]
        classes[label] += 1
        words[label].update(tokens(example["text"]))
    if not classes:
        raise ValueError("provide at least one training example")
    vocabulary = set().union(*(set(count) for count in words.values()))
    denominators = {label: sum(counts.values()) + len(vocabulary) for label, counts in words.items()}

    def predict(text):
        observed = [word for word in tokens(text) if word in vocabulary]
        scores = {}
        for label, count in classes.items():
            denominator = denominators[label]
            scores[label] = math.log(count / classes.total()) + sum(
                math.log((words[label][word] + 1) / denominator) for word in observed
            )
        maximum = max(scores.values())
        weights = {label: math.exp(score - maximum) for label, score in scores.items()}
        total = sum(weights.values())
        return {"label": sorted(scores, key=lambda label: (-scores[label], label))[0],
                "known_tokens": len(observed),
                "probabilities": {label: value / total for label, value in sorted(weights.items())}}

    return predict


def run(data):
    return fit(data["training"])(data["text"])


if __name__ == "__main__":
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, nargs="?", default=Path(__file__).with_name("example.json"))
    args = parser.parse_args()
    try:
        result = run(json.loads(args.input.read_text(encoding="utf-8")))
    except (OSError, ValueError, KeyError, TypeError, IndexError, OverflowError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
