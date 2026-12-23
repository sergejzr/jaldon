#!/usr/bin/env python3
"""Validate alphabetic/topic shards, provenance, generated data, and build repeatability."""
import csv
import hashlib
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALLOWED = set("ABCD")
LEX_FIELDS = ["id", "yal", "ru", "status", "sources", "note", "topic", "style"]
EXPR_FIELDS = ["id", "yal", "ru", "status", "sources", "topic", "style", "note"]
UNCERTAIN_FIELDS = ["yal", "ru_hypothesis", "status", "sources"]


def fail(message: str) -> None:
    raise SystemExit(f"ERROR: {message}")


def norm(value: str) -> str:
    return unicodedata.normalize("NFC", value).casefold()


def read_rows(path: Path, fields: list[str]) -> list[dict[str, str]]:
    try:
        raw = path.read_bytes()
        rows = list(csv.DictReader(raw.decode("utf-8-sig").splitlines(), delimiter="\t"))
    except (UnicodeDecodeError, csv.Error) as exc:
        fail(f"invalid UTF-8/TSV in {path.relative_to(ROOT)}: {exc}")
    if rows and list(rows[0].keys()) != fields:
        fail(f"invalid columns in {path.relative_to(ROOT)}")
    if not rows:
        fail(f"empty shard {path.relative_to(ROOT)}")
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
        form = norm(row["yal"])
        if form in forms:
            fail(f"duplicate {kind} form at row {i}: {row['yal']}")
        forms.add(form)
        if not row["topic"] or not row["style"]:
            fail(f"missing topic/style in {kind} row {i}")


def main() -> None:
    lex_files = sorted((ROOT / "data/lexicon/by-letter").glob("*.tsv"))
    expr_files = sorted((ROOT / "data/expressions/by-topic").glob("*.tsv"))
    if not lex_files or not expr_files:
        fail("missing alphabetic or thematic TSV shards")
    if any((ROOT / p).exists() for p in ("data/lexicon.tsv", "data/lexicon.jsonl", "data/expressions.tsv", "data/expressions.jsonl")):
        fail("oversized monolithic data file found; use shards")
    lex: list[dict[str, str]] = []
    expressions: list[dict[str, str]] = []
    for p in lex_files:
        rows = read_rows(p, LEX_FIELDS)
        letter = re.sub(r"-\d{2}$", "", p.stem)
        if p.stat().st_size > 180_000:
            fail(f"oversized alphabetical shard: {p.name}")
        forms = [norm(r["yal"]) for r in rows]
        if forms != sorted(forms):
            fail(f"lexicon shard is not alphabetically sorted: {p.name}")
        if any(not norm(r["yal"]) or norm(r["yal"])[0] != letter for r in rows):
            fail(f"wrong initial letter in shard {p.name}")
        lex.extend(rows)
    for p in expr_files:
        rows = read_rows(p, EXPR_FIELDS)
        if any(r["topic"] != p.stem for r in rows):
            fail(f"topic mismatch in shard {p.name}")
        expressions.extend(rows)
    check_rows(lex, "lexicon")
    check_rows(expressions, "expression")
    uncertain = read_rows(ROOT / "data/uncertain.tsv", UNCERTAIN_FIELDS)
    if any(r["status"] != "C" for r in uncertain):
        fail("uncertain.tsv contains a non-C record")
    if len(lex) != 10000 or len(expressions) != 1000 or len(uncertain) != 244:
        fail(f"unexpected counts: lexicon={len(lex)}, expressions={len(expressions)}, uncertain={len(uncertain)}")
    expected_status = {"A": 220, "B": 279, "C": 0, "D": 9501}
    actual_status = {s: sum(r["status"] == s for r in lex) for s in "ABCD"}
    if actual_status != expected_status:
        fail(f"unexpected status counts: {actual_status}")
    sources = json.loads((ROOT / "data/sources.json").read_text(encoding="utf-8"))
    source_ids = {x["id"] for x in sources["owner_provided_ids"]} | set(sources.get("package_refs", {}))
    for kind, rows in (("lexicon", lex), ("expression", expressions), ("uncertain", uncertain)):
        for i, row in enumerate(rows, 1):
            for source_id in (x for x in row.get("sources", "").split(",") if x):
                if source_id in {"—", "-"}:
                    continue
                if source_id not in source_ids and not source_id.startswith("editorial:"):
                    fail(f"unresolved source ID {source_id} in {kind} row {i}")
    checksums = json.loads((ROOT / "data/source_checksums.json").read_text(encoding="utf-8"))["files"]
    # The published wordform index is a generated derivative of the withheld
    # source index, so its bytes must not equal the original source checksum.
    # Its published bytes are checked against manifest.json below.
    for relative, source_name in (("data/neologisms-source.txt", "07_Additional_neologisms.txt"),):
        if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != checksums[source_name]["sha256"]:
            fail(f"source was changed or wrong file copied: {relative}")
    if (ROOT / "data/corpus").exists():
        fail("original corpus text must remain outside the distributable package")
    private_corpus = ROOT / ".private-import/source/01_Corpus_Starostarponicum.txt"
    if private_corpus.exists() and hashlib.sha256(private_corpus.read_bytes()).hexdigest() != checksums["01_Corpus_Starostarponicum.txt"]["sha256"]:
        fail("private QA corpus hash differs from the recorded original")

    expected_json = {p.with_suffix(".jsonl") for p in lex_files + expr_files}
    actual_json = set((ROOT / "data/lexicon/by-letter").glob("*.jsonl")) | set((ROOT / "data/expressions/by-topic").glob("*.jsonl"))
    if expected_json != actual_json:
        fail("JSONL shard set does not match TSV sources")
    generated = sorted(expected_json) + [ROOT / "data/lexicon/README.md", ROOT / "data/expressions/README.md", ROOT / "YALDONIAN.md", ROOT / "manifest.json"]
    before = {p: p.read_bytes() for p in generated}
    subprocess.run([sys.executable, str(ROOT / "scripts/build.py")], check=True)
    after = {p: p.read_bytes() for p in generated}
    if before != after:
        fail("generated files were stale or build is not reproducible; rerun build.py")
    for tsv_path in lex_files + expr_files:
        rows = read_rows(tsv_path, LEX_FIELDS if tsv_path in lex_files else EXPR_FIELDS)
        json_rows = [json.loads(line) for line in tsv_path.with_suffix(".jsonl").read_text(encoding="utf-8").splitlines()]
        if len(rows) != len(json_rows):
            fail(f"TSV/JSONL count mismatch: {tsv_path.name}")
        for row, rec in zip(rows, json_rows):
            if rec["id"] != row["id"] or rec["yal"] != row["yal"] or rec["ru"] != row["ru"] or rec["status"] != row["status"]:
                fail(f"TSV/JSONL mismatch in {tsv_path.name} at {row['id']}")
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    for path, meta in manifest["files"].items():
        data = (ROOT / path).read_bytes()
        if len(data) != meta["bytes"] or hashlib.sha256(data).hexdigest() != meta["sha256"]:
            fail(f"manifest integrity mismatch: {path}")
    print(f"OK: {len(lex)} words in {len(lex_files)} alphabetic shards, {len(expressions)} expressions in {len(expr_files)} topic shards, {len(uncertain)} C entries")


if __name__ == "__main__":
    main()
