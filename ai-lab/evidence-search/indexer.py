"""Maintain and query a local SQLite full-text index of a UTF-8 document folder."""
import argparse
import hashlib
import json
import os
import re
import sqlite3
from contextlib import closing
from pathlib import Path


def chunks(text, size=24):
    lines = text.splitlines()
    for offset in range(0, len(lines), size):
        block = "\n".join(lines[offset:offset + size])
        if block.strip():
            yield offset + 1, min(offset + size, len(lines)), block


def fail_scan(error):
    raise error


def sync(database, root):
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("source must be a directory")
    with closing(sqlite3.connect(database, timeout=30)) as db, db:
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS corpus (root TEXT PRIMARY KEY)")
        db.execute("CREATE TABLE IF NOT EXISTS docs (path TEXT PRIMARY KEY, digest TEXT NOT NULL)")
        db.execute("CREATE VIRTUAL TABLE IF NOT EXISTS passages USING fts5(path UNINDEXED, first_line UNINDEXED, last_line UNINDEXED, body)")
        owner = db.execute("SELECT root FROM corpus").fetchone()
        if owner and owner[0] != str(root):
            raise ValueError("this database belongs to another source folder")
        db.execute("INSERT OR IGNORE INTO corpus VALUES (?)", (str(root),))
        existing = dict(db.execute("SELECT path, digest FROM docs"))
        counts = dict(added=0, updated=0, unchanged=0, removed=0)
        for parent, _, names in os.walk(root, onerror=fail_scan):
            for name in sorted(names):
                path = Path(parent, name)
                if path.suffix.lower() not in {".md", ".txt"} or path.is_symlink() or not path.is_file():
                    continue
                key = path.relative_to(root).as_posix()
                raw = path.read_bytes()
                digest = hashlib.sha256(raw).hexdigest()
                previous = existing.pop(key, None)
                if previous == digest:
                    counts["unchanged"] += 1
                    continue
                body = raw.decode("utf-8-sig")
                if previous is not None:
                    db.execute("DELETE FROM passages WHERE path=?", (key,))
                db.executemany("INSERT INTO passages VALUES (?,?,?,?)",
                               ((key, first, last, block) for first, last, block in chunks(body)))
                db.execute("INSERT OR REPLACE INTO docs VALUES (?,?)", (key, digest))
                counts["added" if previous is None else "updated"] += 1
        for missing in existing:
            db.execute("DELETE FROM passages WHERE path=?", (missing,))
            db.execute("DELETE FROM docs WHERE path=?", (missing,))
        counts["removed"] = len(existing)
        return counts


def open_index(database):
    uri = Path(database).resolve().as_uri() + "?mode=ro"
    db = sqlite3.connect(uri, uri=True, timeout=5)
    db.row_factory = sqlite3.Row
    return db


def search(database, query, limit=5, *, with_revision=False):
    if not 1 <= limit <= 100:
        raise ValueError("limit must be from 1 to 100")
    terms = list(dict.fromkeys(re.findall(r"[^\W_]+", query.casefold())))
    if not terms:
        return []
    if len(terms) > 64:
        raise ValueError("query exceeds 64 unique terms")
    expression = " OR ".join(f'"{term}"' for term in terms)
    revision = "(SELECT digest FROM docs WHERE docs.path=passages.path) AS revision," if with_revision else ""
    with closing(open_index(database)) as db:
        rows = db.execute(f"""
            SELECT path, first_line, last_line, {revision}
                   snippet(passages, 3, '[', ']', ' … ', 24) AS excerpt
            FROM passages WHERE passages MATCH ?
            ORDER BY rank, path, first_line LIMIT ?
        """, (expression, limit))
        return [dict(row) for row in rows]


class StaleCitation(ValueError):
    """The document was updated or removed after the search."""


def cited_passage(database, path, revision, first_line):
    with closing(open_index(database)) as db:
        db.execute("BEGIN")
        document = db.execute("SELECT digest FROM docs WHERE path=?", (path,)).fetchone()
        if document is None or document["digest"] != revision:
            raise StaleCitation("Document changed or was removed. Run your search again.")
        passage = db.execute("""
            SELECT body, first_line, last_line FROM passages
            WHERE path=? AND first_line=? LIMIT 1
        """, (path, first_line)).fetchone()
        return dict(passage) if passage is not None else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path("evidence.db"))
    commands = parser.add_subparsers(dest="command", required=True)
    ingest = commands.add_parser("sync")
    ingest.add_argument("folder", type=Path)
    find = commands.add_parser("search")
    find.add_argument("query")
    find.add_argument("--limit", type=int, default=5)
    args = parser.parse_args()
    try:
        result = sync(args.db, args.folder) if args.command == "sync" else search(args.db, args.query, args.limit)
    except (OSError, sqlite3.Error, ValueError) as error:
        parser.exit(1, f"error: {error}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
