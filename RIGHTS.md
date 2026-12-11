# Rights and provenance

## Owner statement

The owner stated in this conversation that the supplied language package was created jointly with ChatGPT and explicitly authorized pushing this project to the public repository `sergejzr/jaldon`. This records the owner's provenance statement and publication instruction; it is not an independent legal audit. The owner requests public creator attribution to Jorundo, with the [Instagram profile](https://www.instagram.com/gora_vfx/) and [VK profile](https://vk.ru/jorundo).

The original song and news texts are excluded from this package and retained only in the local, git-ignored QA source folder. The public lexicon, grammar, and expression set provide the language reference. Source IDs and package checksums are retained for provenance; they do not include the omitted texts. Audio, video, chats, personal data, tokens, and environment files are not included.

## Licensing

No blanket license is asserted by this repository. A public push is not treated as an implicit MIT or CC BY license grant. The owner may choose a license for code and original documentation later, with explicit exclusions for any material that should not be relicensed. Until then, the default legal status applies.

## Provenance records

- `data/sources.json` maps corpus source IDs to their type and title and marks the original texts as local QA only.
- `data/source_checksums.json` records SHA-256 values for the supplied package; it does not duplicate the old combined package as a source.
- The original corpus is retained byte-for-byte only in the local `.private-import/source/` directory, which is excluded by `.gitignore`.
- `data/wordform-index.txt` is an index, not a dictionary. `data/neologisms-source.txt` is the separate experimental source list; its forms are also represented in the main lexicon.
- `08_Knowledge_Combined.txt` and `README_DE.txt` are not treated as independent linguistic sources.
