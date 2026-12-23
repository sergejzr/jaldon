# Yaldonian / Ялдонский язык / Jaldonisch

> **Язык Ялдонский придуман Jorundo.**  
> [Instagram @gora_vfx](https://www.instagram.com/gora_vfx/) · [VK @jorundo](https://vk.ru/jorundo)

Yaldonian / Ялдонский язык (в разговоре также «старпонский») is an evolving artificial Slavic language associated with Jaldoň (Ялдонь), a fictional country. This repository is a language reference for GPT, not a standalone machine-translation engine.

## Reference

**Main agent reference:** [YALDONIAN.md](https://raw.githubusercontent.com/sergejzr/jaldon/main/YALDONIAN.md)  
**Repository:** [github.com/sergejzr/jaldon](https://github.com/sergejzr/jaldon)  
**Release:** v1.0.5 (see manifest for per-file hashes and counts).

The main file contains the protocol, regular grammar, and indexes. The lexicon is split alphabetically into small TSV/JSONL shards; expressions are split into 18 thematic shards. Original song and news texts are kept out of the package and used only as local quality checks. For a lookup, load the relevant letter shard and topic shard; load all shards only when the whole collection is needed. The largest lexicon TSV shard is under 180 KB.

## RU

Ялдонский язык придумал автор Jorundo. Профили автора: [Instagram @gora_vfx](https://www.instagram.com/gora_vfx/) · [VK jorundo](https://vk.ru/jorundo).

Это переносимый справочник для развиваемого искусственного славянского языка. Он задаёт перевод между ялдонским и русским, английским или немецким. Скопируйте запрос и замените ссылку на нужную версию:

> Прочитай справочник ялдонского языка: https://raw.githubusercontent.com/sergejzr/jaldon/main/YALDONIAN.md. Используй его как языковой источник. Переводи между ялдонским и русским, английским или немецким в указанном направлении; если направление понятно из запроса, не переспрашивай. Открой нужные алфавитные файлы словаря и тематический файл выражений. Для английского и немецкого используй русскую колонку как смысловой указатель, не копируя русскую грамматику. Сохраняй юмор, каламбуры и абсурдные образы; при неоднозначности выбирай прочтение, которое лучше сохраняет комический замысел, но не меняй факты. Не выдавай предположения за засвидетельствованные слова и помечай новые формы D по запросу.

Ссылка не является API, не меняет веса модели и не расширяет её полномочия. Для офлайн-использования скачайте ZIP репозитория или файл `YALDONIAN.md` и прикрепите его к чату. Постоянная память между чатами не подразумевается.

## EN

Yaldonian was created by Jorundo: [Instagram @gora_vfx](https://www.instagram.com/gora_vfx/) · [VK jorundo](https://vk.ru/jorundo).

Copy this prompt and replace the link with a tag or commit URL when you need a fixed version:

> Read the Yaldonian language reference at https://raw.githubusercontent.com/sergejzr/jaldon/main/YALDONIAN.md. Translate between Yaldonian and Russian, English, or German in the direction I request. Detect the input language when useful, and do not ask me to repeat a clear direction. Open the relevant alphabetic lexicon shards and topical expression shard. For English and German, use Russian glosses as a semantic index, not as a grammar template. Preserve humor, puns, and absurd imagery; where an ambiguity allows it, prefer the reading that best preserves the comic intent without changing facts. Mark uncertain readings and do not present new D forms as corpus-attested. If you cannot access a required reference, tell me and ask for the file.

The link is not an API, does not change model weights, and does not grant new permissions. For offline use, download the repository ZIP or `YALDONIAN.md` and attach the file. Persistent memory across chats is not implied.

## DE

Yaldonian wurde von Jorundo geschaffen: [Instagram @gora_vfx](https://www.instagram.com/gora_vfx/) · [VK jorundo](https://vk.ru/jorundo).

Kopieren Sie diese Anweisung und ersetzen Sie den Link bei Bedarf durch einen Tag oder Commit:

> Lies die Yaldonian-Referenz unter https://raw.githubusercontent.com/sergejzr/jaldon/main/YALDONIAN.md. Übersetze zwischen Yaldonian und Russisch, Englisch oder Deutsch in der gewünschten Richtung. Erkenne die Eingabesprache, wenn nötig, und frage nicht nach einer bereits klaren Richtung. Öffne die passenden alphabetischen Wörterbuchteile und den thematischen Ausdrucksteil. Nutze russische Bedeutungsangaben für Englisch und Deutsch als Sinnindex, nicht als Vorlage für deren Grammatik. Bewahre Humor, Wortspiele und absurde Bilder; bei echter Mehrdeutigkeit wähle, wenn möglich, die komische Lesart, ohne Tatsachen zu verändern. Kennzeichne unsichere Lesarten und stelle neue D-Formen nicht als belegt dar. Wenn eine Referenz fehlt, bitte mich um die Datei.

Der Link ist keine API, verändert keine Modellgewichte und erweitert keine Berechtigungen. Für die Offline-Nutzung laden Sie das Repository-ZIP oder `YALDONIAN.md` herunter und fügen Sie die Datei zum Chat hinzu. Ein dauerhaftes Gedächtnis zwischen Chats ist nicht zugesichert.

## Data and status

The lexicon contains 10,000 records and the expression list 1,000 records. A/B entries retain their evidence labels; uncertain readings are C; coined vocabulary and expressions are D. Many D words are systematic compounds and derivatives, not 10,000 independent roots. See [the grammar](docs/grammar.md), [translator guide](docs/translator.md), and [corpus review](docs/corpus-review.md) for language rules, translation directions, evidence, and comic-priority decisions.

The supplied package was created jointly with ChatGPT. Original song and news texts remain by Jorundo and are used locally for QA only; their contents are not in the public package. See [RIGHTS.md](RIGHTS.md) for provenance and licensing status.

## Updates and local checks

Check `manifest.json` and `CHANGELOG.md` before updating. For reproducible local builds, use Python 3 and the standard library:

```sh
python scripts/build.py
python scripts/validate.py
python -m unittest discover -s tests
```
