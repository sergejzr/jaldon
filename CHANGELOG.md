# Changelog

## 1.0.5

- Updated private corpus QA metadata for the expanded song set and sixth news item.
- Added explicit Russian, English, and German translation directions and semantic-pivot guidance.
- Made comic intent the tie-breaker for genuine linguistic ambiguities.


## 1.0.4

- Made the owner-provided opening and closing lines mandatory for complete news texts.
- Added the news rule to the grammar, translation protocol, and generated reference.

## 1.0.3

- Split the lexicon into alphabetic, size-limited TSV/JSONL shards.
- Split expressions into thematic TSV/JSONL shards.
- Replaced the oversized combined file with a compact grammar and data index.

## 1.0.2

- Moved creator attribution to a prominent block at the top of the README.

## 1.0.1

- Added creator attribution and the requested Instagram and VK links.

## 1.0.0 — first public language reference

- Added a full grammar with observed forms separated from editorial conventions.
- Published the 10,000-record tagged lexicon and 1,000 tagged expressions.
- Preserved the original corpus byte-for-byte and added source IDs, hashes, uncertainty records, and a wordform index.
- Added a reproducible offline builder and validator.
