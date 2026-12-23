CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE IF NOT EXISTS language_entry (
    kind TEXT NOT NULL,
    record_id TEXT NOT NULL,
    yal TEXT NOT NULL,
    ru TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('A','B','C','D')),
    sources TEXT NOT NULL DEFAULT '',
    topic TEXT NOT NULL,
    style TEXT NOT NULL,
    note TEXT NOT NULL DEFAULT '',
    document TEXT NOT NULL,
    embedding vector(4096),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (kind, record_id)
);
CREATE INDEX IF NOT EXISTS language_entry_topic_idx ON language_entry(topic, style);
CREATE INDEX IF NOT EXISTS language_entry_status_idx ON language_entry(status);
