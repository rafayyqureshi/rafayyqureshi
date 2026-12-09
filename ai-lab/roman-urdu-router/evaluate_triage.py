"""Measure selective routing on the original test split and a synthetic challenge."""
import json
from pathlib import Path

from app import fit, tokens
from benchmark import load_tickets
from triage import decide

ROOT = Path(__file__).resolve().parent


def summarize(rows, predict):
    outcomes = []
    for row in rows:
        result = decide(predict, row["text"])
        outcomes.append({"id": row["id"], "expected": row["expected"],
                         "queue": result["queue"], "reasons": result["reasons"]})
    routed = [row for row in outcomes if row["queue"] is not None]
    correct = sum(row["expected"] == row["queue"] for row in routed)
    review_cases = [row for row in outcomes if row["expected"] == "review"]
    return {"total": len(rows), "routed": len(routed), "correct_auto_routes": correct,
            "review_required_cases": len(review_cases),
            "correctly_deferred": sum(row["queue"] is None for row in review_cases),
            "coverage": len(routed) / len(rows),
            "accuracy_among_routed": correct / len(routed) if routed else None,
            "outcomes": outcomes}


if __name__ == "__main__":
    train, test = load_tickets(ROOT / "tickets.tsv")
    predict = fit(train)
    original = [{"id": f"test-{i}", "expected": r["label"], "text": r["text"]}
                for i, r in enumerate(test, 1)]
    challenge = [json.loads(line) for line in (ROOT / "challenge.jsonl").read_text().splitlines()]
    seen = {tuple(tokens(r["text"])) for r in train + test}
    for row in challenge:
        key = tuple(tokens(row["text"]))
        if key in seen:
            raise ValueError("challenge duplicates a normalized message")
        seen.add(key)
    print(json.dumps({"held_out": summarize(original, predict),
                      "challenge": summarize(challenge, predict)}, indent=2))
