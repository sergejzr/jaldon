"""Import public lexicon/expression JSONL and build optional pgvector embeddings."""
import csv
import json
import os
from pathlib import Path

import httpx
import psycopg

DB = os.environ["DATABASE_URL"]
URL = os.environ["EMBEDDING_URL"]
MODEL = os.environ["EMBEDDING_MODEL"]
KEY = os.getenv("EMBEDDING_API_KEY", "")


def records():
    for folder in (Path("/app/data/lexicon/by-letter"), Path("/app/data/expressions/by-topic")):
        for path in sorted(folder.glob("*.jsonl")):
            for line in path.read_text(encoding="utf-8").splitlines():
                obj = json.loads(line)
                yield {"kind": "lexicon" if "lexicon" in str(folder) else "expression", "record_id": obj["id"], "yal": obj["yal"], "ru": obj.get("ru", ""), "status": obj.get("status", "D"), "sources": ",".join(obj.get("sources", [])), "topic": obj.get("topic", ""), "style": obj.get("style", ""), "note": obj.get("note", ""), "document": json.dumps(obj, ensure_ascii=False)}
    uncertain_path = Path("/app/data/uncertain.tsv")
    if uncertain_path.exists():
        with uncertain_path.open(encoding="utf-8", newline="") as handle:
            for index, obj in enumerate(csv.DictReader(handle, delimiter="\t"), 1):
                document = {
                    "id": f"uncertain-{index:04d}", "yal": obj["yal"],
                    "ru": obj["ru_hypothesis"], "status": "C",
                    "sources": [obj.get("sources", "")],
                    "note": "Uncertain contextual hypothesis; not a confirmed word-for-word gloss.",
                }
                yield {
                    "kind": "uncertain", "record_id": document["id"],
                    "yal": document["yal"], "ru": document["ru"], "status": "C",
                    "sources": document["sources"][0], "topic": "uncertain",
                    "style": "uncertain", "note": document["note"],
                    "document": json.dumps(document, ensure_ascii=False),
                }


def main():
    all_records = list(records())
    with psycopg.connect(DB) as conn:
        with conn.cursor() as cur:
            cur.executemany("INSERT INTO language_entry(kind,record_id,yal,ru,status,sources,topic,style,note,document) VALUES (%(kind)s,%(record_id)s,%(yal)s,%(ru)s,%(status)s,%(sources)s,%(topic)s,%(style)s,%(note)s,%(document)s) ON CONFLICT(kind,record_id) DO UPDATE SET yal=excluded.yal,ru=excluded.ru,status=excluded.status,sources=excluded.sources,topic=excluded.topic,style=excluded.style,note=excluded.note,document=excluded.document", all_records)
    step = int(os.getenv("EMBEDDING_BATCH_SIZE", "8"))
    headers = {"Authorization": f"Bearer {KEY}"} if KEY else {}
    with httpx.Client(timeout=180) as client, psycopg.connect(DB) as conn:
        missing = {(kind, record_id) for kind, record_id in conn.execute("SELECT kind,record_id FROM language_entry WHERE embedding IS NULL").fetchall()}
        pending = [row for row in all_records if (row["kind"], row["record_id"]) in missing]
        conn.commit()
        print(f"embedding {len(pending)} records; already complete {len(all_records)-len(pending)}", flush=True)
        for start in range(0, len(pending), step):
            batch = pending[start:start+step]
            texts = [f"Yaldonian: {r['yal']}\nRussian meaning: {r['ru']}\nTopic: {r['topic']}\nStyle: {r['style']}" for r in batch]
            response = client.post(URL, headers=headers, json={"model": MODEL, "input": texts})
            response.raise_for_status()
            vectors = [x["embedding"] for x in response.json()["data"]]
            with conn.transaction():
                for row, vector in zip(batch, vectors):
                    conn.execute("UPDATE language_entry SET embedding=%s::vector WHERE kind=%s AND record_id=%s", (vector, row["kind"], row["record_id"]))
            print(f"embedded {min(start+step, len(pending))}/{len(pending)}", flush=True)
    print(f"imported {len(all_records)} public records; embedding complete")


if __name__ == "__main__":
    main()
