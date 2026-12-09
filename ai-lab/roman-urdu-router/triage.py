"""Turn a JSONL inbox into a reproducible routing or human-review manifest."""
import argparse
import json
import os
import re
import tempfile
from pathlib import Path

from app import fit, tokens
from benchmark import load_tickets


def decide(predict, text):
    result = predict(text)
    ranked = sorted(result["probabilities"].items(), key=lambda item: (-item[1], item[0]))
    best, score = ranked[0]
    runner_score = ranked[1][1] if len(ranked) > 1 else 0
    reasons = []
    if result["known_tokens"] < 2 or result["known_tokens"] / max(len(tokens(text)), 1) < 0.4:
        reasons.append("limited_vocabulary")
    if score < 0.65 or score - runner_score < 0.25:
        reasons.append("weak_preference")
    clauses = re.split(r"\b(?:aur|lekin|magar|but|also|and)\b|[;!?\n]+", text, flags=re.I)
    if len(clauses) > 1:
        intents = set()
        for clause in clauses:
            part = predict(clause)
            if part["known_tokens"] >= 2 and max(part["probabilities"].values()) >= 0.60:
                intents.add(part["label"])
        if len(intents) > 1:
            reasons.append("competing_requests")
    return {"action": "review" if reasons else "route", "queue": None if reasons else best,
            "reasons": reasons, "suggestions": [{"queue": label, "model_score": round(value, 4)}
                                               for label, value in ranked[:2]]}


def process(training_file, inbox, output):
    if output.resolve() in {inbox.resolve(), training_file.resolve()}:
        raise ValueError("choose an output separate from the inputs")
    training, _ = load_tickets(training_file)
    predict = fit(training)
    seen = set()
    temporary = None
    try:
        with inbox.open(encoding="utf-8") as source, tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=output.parent, delete=False
        ) as target:
            temporary = Path(target.name)
            for line, raw in enumerate(source, 1):
                try:
                    row = json.loads(raw)
                    if not isinstance(row, dict):
                        raise ValueError("expected an object")
                    identifier, text = row.get("id"), row.get("text")
                    if not isinstance(identifier, str) or not identifier.strip() or identifier in seen:
                        raise ValueError("expected a unique nonempty string ID")
                    if not isinstance(text, str) or not text.strip():
                        raise ValueError("expected nonempty text")
                    seen.add(identifier)
                    target.write(json.dumps({"id": identifier, **decide(predict, text)}) + "\n")
                except ValueError as error:
                    raise ValueError(f"inbox line {line}: {error}") from error
        os.replace(temporary, output)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inbox", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--training", type=Path, default=Path(__file__).with_name("tickets.tsv"))
    args = parser.parse_args()
    try:
        process(args.training, args.inbox, args.output)
    except (ValueError, OSError) as error:
        parser.exit(1, f"triage: {error}\n")
