# Corpus review

## Scope

The owner-provided review copy dated 13 December 2026 contains 20 songs (with two versions of S06), six news items, and two fragment sections. N06 is the added sixth news item. The complete text remains in the local QA area and is not included in this repository. Public metadata records source IDs and a checksum only.

## What the corpus supports

The corpus supplies a broad comic and lyrical register, recurring roots, names, technical and civic compounds, and examples of case and verb variation. It does not consistently supply complete paradigms. A form occurring in a song or news text is evidence for that form and its local context; it is not automatically a productive grammatical rule.

Keep these distinctions in the dictionary:

- **A:** a form or meaning directly present in the owner-provided material or explicitly glossed by the owner.
- **B:** a contextual reading or a reconstructed headword needed to describe observed forms.
- **C:** a reading that remains uncertain.
- **D:** a new editorial form created under the working grammar.

Inflected forms, spelling variants, and compounds may deserve separate entries when a translator needs to recognize them. Do not silently flatten them into one spelling.

## Resolving variation

Preserve the exact spelling and punctuation of quotations. In new language, use the regular grammar as a default, then preserve an established lexical exception. When the evidence allows more than one reading, follow the author's comic intention: prefer the interpretation that keeps a pun, absurd image, double meaning, or playful mismatch working. Do not regularize a joke into ordinary prose. If the intended joke cannot be inferred safely, offer the plausible readings briefly.

Comic intent does not authorize changing names, quantities, events, or fixed user wording. Keep factual content intact in news; the humor belongs in the language and wordplay, not in invented facts.

## Translation coverage

The published lexicon's gloss column is Russian. The package can guide GPT translation between Yaldonian and Russian, English, or German by identifying the source meaning first, consulting the lexical and grammatical evidence, then generating or decoding Yaldonian. English and German are supported through that semantic pivot; multilingual embeddings on the owner’s Marvin service can improve candidate retrieval once connected. Their lexical glosses are not separately attested for every entry. Treat uncommon or ambiguous senses accordingly.

This repository is a language reference and GPT instruction package. It does not contain a standalone machine-translation engine. A model using the reference must load the relevant alphabetic lexicon shards and the topical expression shard when needed.
