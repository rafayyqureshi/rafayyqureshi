# Evidence Search

Search a changing folder of incident runbooks, support notes or internal documentation. A local SQLite FTS5 index ranks passages with BM25 and returns the relative file path, original line range and a highlighted excerpt.

## Try it

Requires Python 3.10+ with SQLite FTS5. Run inside this folder.

```sh
python indexer.py sync sample
python indexer.py search "handover scan"
python -m unittest -v
```

The sample query finds the handover procedure in `dispatch.md`, lines 1–4. To use your own folder, choose a separate index with `python indexer.py --db team.db sync /path/to/docs`. Run sync again after adding, editing or deleting documents. The original in-memory JSON ranking CLI is also available through `python app.py example.json`.

## Storage and failure behavior

The scanner reads UTF-8 Markdown and text files and hashes their contents. Changed files replace their indexed passages. An unchanged file incurs a read and hash but skips tokenization and index writes. Deletions propagate during the same transaction. Each database records its source directory to prevent a sync of another folder from removing its contents.

A sync takes a single SQLite write transaction. WAL mode lets readers query the last committed index while the writer builds the next version. A decoding or directory traversal error rolls back the batch. The filesystem itself can change during a scan, so run sync again after active edits finish.

Passages cover 24 source lines each. Fixed boundaries keep citations reproducible at the cost of occasionally splitting a paragraph. The search favors shared terms and offers no synonym expansion. Readers need filesystem access to the source documents to follow a citation.

## Reproduce the workload

```sh
python bench.py
```

[One measured run](benchmark-result.json) indexed 1,000 generated documents in 36.59 ms. Across 100 queries, median latency was 1.086 ms and p95 was 1.316 ms, including opening a read connection per query. Each query includes a distinctive depot identifier. All 100 retrieved the intended document first. This workload exercises identifier lookup on a small, warm, synthetic corpus. Human relevance judgments on real runbooks are still needed to evaluate natural-language retrieval.
