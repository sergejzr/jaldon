import csv
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def rows(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


class ProjectDataTests(unittest.TestCase):
    def test_expansion_counts_and_statuses(self):
        lex = rows("data/lexicon.tsv")
        counts = {status: sum(r["status"] == status for r in lex) for status in "ABCD"}
        self.assertEqual(len(lex), 10000)
        self.assertEqual(counts, {"A": 220, "B": 279, "C": 0, "D": 9501})

    def test_expression_count_and_tags(self):
        expressions = rows("data/expressions.tsv")
        self.assertEqual(len(expressions), 1000)
        self.assertTrue(all(r["topic"] and r["style"] and r["status"] in "ABCD" for r in expressions))
        self.assertGreaterEqual(len({r["topic"] for r in expressions}), 18)

    def test_manual_translation_cases_cover_required_categories(self):
        cases = json.loads((ROOT / "tests/translation_cases.json").read_text(encoding="utf-8"))
        kinds = {case["kind"] for case in cases}
        self.assertTrue({"exact_allowed_gloss", "meaning_preservation", "preserve_names_numbers",
                         "no_new_d_status", "mark_uncertainty", "avoid_unrequested_obscenity",
                         "distinguish_citation_from_new_form"}.issubset(kinds))
        self.assertTrue(all(case["status"] == "manual_model" for case in cases))

    def test_multword_qa_phrases_are_not_published_as_lexicon_entries(self):
        for row in rows("data/lexicon.tsv"):
            source_ids = row["sources"].split(",")
            if any(source_id.startswith(("S", "N", "F")) for source_id in source_ids):
                self.assertEqual(len(row["yal"].split()), 1, row["id"])

    def test_creator_attribution_is_in_public_entry_points(self):
        for name in ("README.md", "YALDONIAN.md", "manifest.json"):
            text = (ROOT / name).read_text(encoding="utf-8")
            self.assertIn("Jorundo", text)
            self.assertIn("https://www.instagram.com/gora_vfx/", text)
            self.assertIn("https://vk.ru/jorundo", text)

    def test_original_corpus_is_qa_only(self):
        checksums = json.loads((ROOT / "data/source_checksums.json").read_text(encoding="utf-8"))
        self.assertIn("01_Corpus_Starostarponicum.txt", checksums["files"])
        self.assertFalse((ROOT / "data/corpus").exists())
        grammar = (ROOT / "docs/grammar.md").read_text(encoding="utf-8").lower()
        self.assertIn("quality checking only", grammar)


if __name__ == "__main__":
    unittest.main()
