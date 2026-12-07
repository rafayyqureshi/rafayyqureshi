"""Repeatable synthetic workload for the incremental index and ranked search."""
import json
import platform
import sqlite3
import statistics
import tempfile
import time
from pathlib import Path
from indexer import sync, search


def timed(function, *args):
    start = time.perf_counter()
    value = function(*args)
    return value, 1000 * (time.perf_counter() - start)


def main():
    with tempfile.TemporaryDirectory() as temp:
        corpus = Path(temp, "docs")
        corpus.mkdir()
        database = Path(temp, "index.db")
        for n in range(1000):
            (corpus / f"{n}.md").write_text(
                f"Shipment exception for depot{n}.\nUse the dispatch ledger to trace late parcels.\n"
            )
        _, build = timed(sync, database, corpus)
        changes, rescan = timed(sync, database, corpus)
        latencies = []
        correct = 0
        for n in range(0, 1000, 10):
            hits, elapsed = timed(search, database, f"depot{n} shipment")
            latencies.append(elapsed)
            correct += bool(hits and hits[0]["path"] == f"{n}.md")
        print(json.dumps({"python": platform.python_version(), "sqlite": sqlite3.sqlite_version,
                          "documents": 1000, "queries": len(latencies), "top1_correct": correct,
                          "build_ms": round(build, 2), "unchanged_scan_ms": round(rescan, 2),
                          "unchanged_documents": changes["unchanged"],
                          "median_query_ms": round(statistics.median(latencies), 3),
                          "p95_query_ms": round(sorted(latencies)[94], 3)}, indent=2))


if __name__ == "__main__":
    main()
