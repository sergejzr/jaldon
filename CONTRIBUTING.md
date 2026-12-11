# Contributing

The owner reviews and approves language changes. An issue or pull request does not by itself establish a language rule.

Before proposing a lemma, give it a stable ID, headform, Russian gloss, status (A/B/C/D), source IDs or an `editorial:` source, note, topic, and style. Add it to the correct `data/lexicon/by-letter/` shard, keeping entries in alphabetic order and each TSV below 180 KB; create a numbered shard for that letter if needed. Include a usage example where helpful. Preserve homonyms and source order. Do not change corpus quotations silently. New forms are D unless they have clear corpus evidence or an explicit owner gloss. Record the word-building rationale for a D formation; do not mechanically count inflectional variants as new lemmas.

For expressions, include a complete Yaldonian form, meaning, topic, style/register, D status where editorial, and source or `editorial:` ID. Add it to `data/expressions/by-topic/<topic>.tsv`, keeping the topic correct. Cover a range of registers while keeping each phrase grammatical and useful.

For approved changes, edit the TSV sources, update the version and changelog, then run:

```sh
python scripts/build.py
python scripts/validate.py
python -m unittest discover -s tests
```

This project uses semantic versioning: patch for corrections, minor for backward-compatible additions, major for incompatible schema or reference changes. Public pull requests require owner review.
