#!/usr/bin/env python3
"""Build and query a local multilingual embedding index for Yaldonian data."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import sqlite3
import struct
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / ".private-import/semantic/config.json"
DEFAULT_INDEX = ROOT / ".private-import/semantic/yaldonian.sqlite3"
DEFAULT_MODEL = "qwen3-embedding-8b"
BATCH_SIZE = 16
LEX_FIELDS = ["id", "yal", "ru", "status", "sources", "note", "topic", "style"]
EXPR_FIELDS = ["id", "yal", "ru", "status", "sources", "topic", "style", "note"]
QUERY_TASK = (
    "Given text in Russian, English, or German, retrieve Yaldonian dictionary entries "
    "and expressions with the closest intended meaning, topic, register, and comic sense."
)


def config() -> tuple[str, str, str | None]:
    stored: dict[str, Any] = {}
    if CONFIG.exists():
        stored = json.loads(CONFIG.read_text(encoding="utf-8"))
    url = os.environ.get("EMBEDDING_URL") or stored.get("embedding_url")
    model = os.environ.get("EMBEDDING_MODEL") or stored.get("embedding_model") or DEFAULT_MODEL
    api_key = os.environ.get("EMBEDDING_API_KEY")
    if not url:
        raise SystemExit(
            "Set EMBEDDING_URL or create .private-import/semantic/config.json "
            "with embedding_url and embedding_model. Do not put credentials in the config."
        )
    return str(url), str(model), api_key


def connect(path: Path) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("PRAGMA synchronous=NORMAL")
    db.execute("""CREATE TABLE IF NOT EXISTS metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL)""")
    db.execute("""CREATE TABLE IF NOT EXISTS entries (
        id TEXT PRIMARY KEY, kind TEXT NOT NULL, yal TEXT NOT NULL, ru TEXT NOT NULL,
        status TEXT NOT NULL, sources TEXT NOT NULL, topic TEXT NOT NULL, style TEXT NOT NULL,
        note TEXT NOT NULL, document TEXT NOT NULL, vector BLOB
    )""")
    return db


def read_rows(path: Path, fields: list[str]) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        if reader.fieldnames != fields:
            raise ValueError(f"Unexpected TSV fields in {path.relative_to(ROOT)}")
        return list(reader)


def load_entries() -> tuple[list[dict[str, str]], str]:
    entries: list[dict[str, str]] = []
    files = sorted((ROOT / "data/lexicon/by-letter").glob("*.tsv")) + sorted(
        (ROOT / "data/expressions/by-topic").glob("*.tsv")
    )
    signature = hashlib.sha256()
    for path in files:
        raw = path.read_bytes()
        signature.update(path.relative_to(ROOT).as_posix().encode())
        signature.update(b"\0")
        signature.update(raw)
        is_expression = "expressions" in path.parts
        fields = EXPR_FIELDS if is_expression else LEX_FIELDS
        for row in read_rows(path, fields):
            kind = "expression" if is_expression else "lexicon"
            document = (
                f"Yaldonian: {row['yal']}\nRussian gloss: {row['ru']}\n"
                f"Topic: {row['topic']}\nRegister: {row['style']}\n"
                f"Evidence: {row['status']}\nNote: {row['note']}"
            )
            entries.append({**row, "kind": kind, "document": document})
    return entries, signature.hexdigest()


def embed(texts: list[str], url: str, model: str, api_key: str | None) -> list[list[float]]:
    payload = json.dumps({"model": model, "input": texts}, ensure_ascii=False).encode("utf-8")
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    request = urllib.request.Request(url, data=payload, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            result = json.loads(response.read())
    except urllib.error.HTTPError as error:
        body = error.read(400).decode("utf-8", "replace")
        raise RuntimeError(f"Embedding request failed with HTTP {error.code}: {body}") from error
    except urllib.error.URLError as error:
        raise RuntimeError(f"Embedding endpoint is unavailable: {error.reason}") from error
    data = result.get("data")
    if not isinstance(data, list) or len(data) != len(texts):
        raise RuntimeError("Embedding endpoint returned an unexpected number of vectors")
    data.sort(key=lambda item: item.get("index", 0))
    vectors = [item.get("embedding") for item in data]
    if any(not isinstance(vector, list) or not vector for vector in vectors):
        raise RuntimeError("Embedding endpoint returned a missing or empty vector")
    dims = len(vectors[0])
    if any(len(vector) != dims for vector in vectors):
        raise RuntimeError("Embedding endpoint returned inconsistent vector dimensions")
    return vectors


def set_meta(db: sqlite3.Connection, key: str, value: str) -> None:
    db.execute("INSERT OR REPLACE INTO metadata(key,value) VALUES(?,?)", (key, value))


def build(index: Path) -> None:
    url, model, api_key = config()
    entries, signature = load_entries()
    db = connect(index)
    current = dict(db.execute("SELECT key,value FROM metadata"))
    if current.get("signature") != signature or current.get("model") != model:
        db.execute("DELETE FROM entries")
        db.execute("DELETE FROM metadata")
        for entry in entries:
            db.execute(
                "INSERT INTO entries VALUES(?,?,?,?,?,?,?,?,?,?,NULL)",
                (entry["id"], entry["kind"], entry["yal"], entry["ru"], entry["status"],
                 entry["sources"], entry["topic"], entry["style"], entry["note"], entry["document"]),
            )
        set_meta(db, "signature", signature)
        set_meta(db, "model", model)
        set_meta(db, "endpoint", url)
        set_meta(db, "complete", "0")
        db.commit()
    pending = db.execute("SELECT id,document FROM entries WHERE vector IS NULL ORDER BY id").fetchall()
    done = 0
    for start in range(0, len(pending), BATCH_SIZE):
        batch = pending[start : start + BATCH_SIZE]
        vectors = embed([row[1] for row in batch], url, model, api_key)
        for (entry_id, _), vector in zip(batch, vectors):
            packed = struct.pack(f"<{len(vector)}f", *vector)
            db.execute("UPDATE entries SET vector=? WHERE id=?", (packed, entry_id))
        db.commit()
        done += len(batch)
        print(f"Embedded {done}/{len(pending)} pending entries", flush=True)
    dimensions = db.execute("SELECT length(vector) FROM entries WHERE vector IS NOT NULL LIMIT 1").fetchone()
    if not dimensions:
        raise RuntimeError("No vectors were created")
    set_meta(db, "dimensions", str(dimensions[0] // 4))
    set_meta(db, "complete", "1")
    db.commit()
    count = db.execute("SELECT COUNT(*) FROM entries WHERE vector IS NOT NULL").fetchone()[0]
    db.close()
    print(f"Indexed {count} lexical and expression records with {model}.")
    print(f"Local index: {index}")


def search(index: Path, query: str, limit: int) -> None:
    if not index.exists():
        raise SystemExit(f"Index does not exist: {index}. Run the build command first.")
    url, model, api_key = config()
    db = connect(index)
    metadata = dict(db.execute("SELECT key,value FROM metadata"))
    if metadata.get("complete") != "1" or metadata.get("model") != model:
        raise SystemExit("Index is incomplete or was built with another model. Rebuild it first.")
    query_text = f"Instruct: {QUERY_TASK}\nQuery: {query}"
    query_vector = embed([query_text], url, model, api_key)[0]
    query_norm = math.sqrt(sum(x * x for x in query_vector))
    records = db.execute(
        "SELECT id,kind,yal,ru,status,sources,topic,style,note,vector "
        "FROM entries WHERE vector IS NOT NULL"
    ).fetchall()
    scored = []
    for row in records:
        blob = row[9]
        vector = struct.unpack(f"<{len(blob)//4}f", blob)
        denom = query_norm * math.sqrt(sum(x * x for x in vector))
        score = sum(a * b for a, b in zip(query_vector, vector)) / denom if denom else 0.0
        scored.append((score, row))
    scored.sort(key=lambda item: item[0], reverse=True)
    for score, row in scored[:limit]:
        entry_id, kind, yal, ru, status, sources, topic, style, note, _ = row
        print(f"{score:.4f}\t{kind}\t{status}\t{entry_id}\t{yal}\t{ru}\t{topic}/{style}\t{sources}")
        if note:
            print(f"\t{note}")
    db.close()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index", type=Path, default=DEFAULT_INDEX)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("build", help="embed the public lexicon and expression shards locally")
    search_parser = sub.add_parser("search", help="retrieve semantically similar lexical records")
    search_parser.add_argument("query", help="Russian, English, German, or Yaldonian text")
    search_parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()
    if args.command == "build":
        build(args.index)
    else:
        search(args.index, args.query, args.limit)


if __name__ == "__main__":
    try:
        main()
    except (OSError, sqlite3.Error, ValueError, RuntimeError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(1)
