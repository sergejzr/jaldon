#!/usr/bin/env python3
"""Validate UTF-8 data, provenance, generated files, and deterministic builds."""
import csv
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALLOWED = set("ABCD")
LEX_FIELDS = ["id", "yal", "ru", "status", "sources", "note", "topic", "style"]
EXPR_FIELDS = ["id", "yal", "ru", "status", "sources", "topic", "style", "note"]
UNCERTAIN_FIELDS = ["yal", "ru_hypothesis", "status", "sources"]
GENERATED = ["data/lexicon.jsonl", "data/expressions.jsonl", "YALDONIAN.md", "manifest.json"]


def fail(message: str) -> None:
    raise SystemExit(f"ERROR: {message}")


def read_rows(path: str, fields: list[str]) -> list[dict[str, str]]:
    try:
        raw = (ROOT / path).read_bytes()
        rows = list(csv.DictReader(raw.decode("utf-8-sig").splitlines(), delimiter="\t"))
    except (UnicodeDecodeError, csv.Error) as exc:
        fail(f"invalid UTF-8/TSV in {path}: {exc}")
    if rows and list(rows[0].keys()) != fields:
        fail(f"invalid columns in {path}: {list(rows[0].keys())}")
    if not rows:
        fail(f"no data rows in {path}")
    return rows


def check_rows(rows: list[dict[str, str]], kind: str) -> None:
    ids, forms = set(), set()
    for i, row in enumerate(rows, 1):
        required = ("id", "yal", "ru", "status", "sources", "topic", "style")
        if any(row.get(k) is None for k in required) or not row["id"] or not row["yal"] or not row["ru"]:
            fail(f"incomplete {kind} row {i}")
        if row["status"] not in ALLOWED:
            fail(f"invalid status in {kind} row {i}")
        if row["id"] in ids:
            fail(f"duplicate {kind} ID {row['id']}")
        ids.add(row["id"])
        form = row["yal"].casefold()
        if form in forms:
            fail(f"duplicate {kind} form at row {i}: {row['yal']}")
        forms.add(form)
        if not row["topic"] or not row["style"]:
            fail(f"missing topic/style in {kind} row {i}")


def main() -> None:
    lex = read_rows("data/lexicon.tsv", LEX_FIELDS)
    expressions = read_rows("data/expressions.tsv", EXPR_FIELDS)
    uncertain = read_rows("data/uncertain.tsv", UNCERTAIN_FIELDS)
    check_rows(lex, "lexicon")
    check_rows(expressions, "expression")
    sources = json.loads((ROOT / "data/sources.json").read_text(encoding="utf-8"))
    source_ids = {x["id"] for x in sources["owner_provided_ids"]}
    source_ids |= set(sources.get("package_refs", {}))
    for kind, rows in (("lexicon", lex), ("expression", expressions), ("uncertain", uncertain)):
        for i, row in enumerate(rows, 1):
            for source_id in (x for x in row.get("sources", "").split(",") if x):
                if source_id in {"—", "-"}:
                    continue
                if source_id not in source_ids and not source_id.startswith("editorial:"):
                    fail(f"unresolved source ID {source_id} in {kind} row {i}")
    if any(row["status"] != "C" for row in uncertain):
        fail("uncertain.tsv contains a non-C record")
    if len(lex) != 10000 or len(expressions) != 1000 or len(uncertain) != 244:
        fail(f"unexpected counts: lexicon={len(lex)}, expressions={len(expressions)}, uncertain={len(uncertain)}")

    checksums = json.loads((ROOT / "data/source_checksums.json").read_text(encoding="utf-8"))["files"]
    for relative, source_name in (("data/wordform-index.txt", "05_Index_korpusa.txt"),
                                  ("data/neologisms-source.txt", "07_Additional_neologisms.txt")):
        data = (ROOT / relative).read_bytes()
        expected = checksums[source_name]["sha256"]
        if hashlib.sha256(data).hexdigest() != expected:
            fail(f"source was changed or wrong file copied: {relative}")
    if (ROOT / "data/corpus").exists():
        fail("original corpus text must remain outside the distributable package")
    private_corpus = ROOT / ".private-import/source/01_Corpus_Starostarponicum.txt"
    if private_corpus.exists() and hashlib.sha256(private_corpus.read_bytes()).hexdigest() != checksums["01_Corpus_Starostarponicum.txt"]["sha256"]:
        fail("private QA corpus hash differs from the recorded original")
    before = {p: (ROOT / p).read_bytes() for p in GENERATED}
    subprocess.run([sys.executable, str(ROOT / "scripts/build.py")], check=True)
    after = {p: (ROOT / p).read_bytes() for p in GENERATED}
    if before != after:
        fail("generated files were stale or build is not reproducible; rerun build.py")
    lex_json = [json.loads(line) for line in after["data/lexicon.jsonl"].decode("utf-8").splitlines()]
    expr_json = [json.loads(line) for line in after["data/expressions.jsonl"].decode("utf-8").splitlines()]
    if len(lex_json) != len(lex) or len(expr_json) != len(expressions):
        fail("TSV/JSONL count mismatch")
    for row, rec in zip(lex, lex_json):
        if rec["id"] != row["id"] or rec["yal"] != row["yal"] or rec["ru"] != row["ru"] or rec["status"] != row["status"]:
            fail(f"TSV/JSONL lexicon mismatch at {row['id']}")
    for row, rec in zip(expressions, expr_json):
        if rec["id"] != row["id"] or rec["yal"] != row["yal"] or rec["ru"] != row["ru"] or rec["status"] != row["status"]:
            fail(f"TSV/JSONL expression mismatch at {row['id']}")
    manifest = json.loads(after["manifest.json"])
    for path, meta in manifest["files"].items():
        data = (ROOT / path).read_bytes()
        if len(data) != meta["bytes"] or hashlib.sha256(data).hexdigest() != meta["sha256"]:
            fail(f"manifest integrity mismatch: {path}")
    print(f"OK: {len(lex)} words, {len(expressions)} expressions, {len(uncertain)} C entries; sources and deterministic build verified")


if __name__ == "__main__":
    main()
