# Yaldonian / Ялдонский язык / Jaldonisch

> **Язык Ялдонский придуман Jorundo вместе с ChatGPT.**  
> [Instagram @gora_vfx](https://www.instagram.com/gora_vfx/) · [VK @jorundo](https://vk.ru/jorundo)

Yaldonian is an evolving artificial Slavic language associated with Jaldoň (Ялдонь), a fictional country. It is not described as a historical natural language, translation service, model, or API.

## Reference

**Main agent reference:** [YALDONIAN.md](https://raw.githubusercontent.com/sergejzr/jaldon/main/YALDONIAN.md)  
**Repository:** [github.com/sergejzr/jaldon](https://github.com/sergejzr/jaldon)  
**Release:** v1.0.3 (see manifest for per-file hashes and counts).

The main file contains the protocol, regular grammar, and indexes. The lexicon is split alphabetically into small TSV/JSONL shards; expressions are split into 18 thematic shards. Original song and news texts are kept out of the package and used only as local quality checks. For a lookup, load the relevant letter shard and topic shard; load all shards only when the whole collection is needed. The largest lexicon TSV shard is under 180 KB.

## RU

Ялдонский язык придумал автор Jorundo при участии ChatGPT. Профили автора: [Instagram @gora_vfx](https://www.instagram.com/gora_vfx/) · [VK jorundo](https://vk.ru/jorundo).

Это переносимый справочник для развиваемого искусственного славянского языка. Скопируйте запрос и замените ссылку на нужную версию:

> Прочитай справочник ялдонского языка: https://raw.githubusercontent.com/sergejzr/jaldon/main/YALDONIAN.md. Используй его как языковой источник и переводи мои сообщения на ялдонский, пока я не попрошу иначе. После справочника открой алфавитный файл словаря для нужной буквы и тематический файл выражений, если он нужен. Если не можешь открыть ссылку или части, скажи об этом и попроси приложить файлы. Не выдавай предположения за засвидетельствованные слова.

Ссылка не является API, не меняет веса модели и не расширяет её полномочия. Для офлайн-использования скачайте ZIP репозитория или файл `YALDONIAN.md` и прикрепите его к чату. Постоянная память между чатами не подразумевается.

## EN

Yaldonian was created by Jorundo with ChatGPT: [Instagram @gora_vfx](https://www.instagram.com/gora_vfx/) · [VK jorundo](https://vk.ru/jorundo).

Copy this prompt and replace the link with a tag or commit URL when you need a fixed version:

> Read the Yaldonian language reference at https://raw.githubusercontent.com/sergejzr/jaldon/main/YALDONIAN.md. Use it as a linguistic reference and translate my messages into Yaldonian until I ask otherwise. Then open the alphabetic lexicon shard for the relevant headword and the relevant topic shard for expressions. If you cannot access the reference or a shard, tell me and ask for the files. Do not present guesses as attested words.

The link is not an API, does not change model weights, and does not grant new permissions. For offline use, download the repository ZIP or `YALDONIAN.md` and attach the file. Persistent memory across chats is not implied.

## DE

Yaldonian wurde von Jorundo mit ChatGPT geschaffen: [Instagram @gora_vfx](https://www.instagram.com/gora_vfx/) · [VK jorundo](https://vk.ru/jorundo).

Kopieren Sie diese Anweisung und ersetzen Sie den Link bei Bedarf durch einen Tag oder Commit:

> Lies die Yaldonian-Referenz unter https://raw.githubusercontent.com/sergejzr/jaldon/main/YALDONIAN.md. Verwende sie als Sprachquelle und übersetze meine Nachrichten ins Yaldonian, bis ich etwas anderes sage. Öffne anschließend den alphabetischen Wörterbuchteil für den benötigten Anfangsbuchstaben und bei Bedarf den thematischen Ausdrucksteil. Wenn du Referenz oder Teile nicht öffnen kannst, sag es bitte und bitte mich um die Dateien. Gib Vermutungen nicht als belegte Wörter aus.

Der Link ist keine API, verändert keine Modellgewichte und erweitert keine Berechtigungen. Für die Offline-Nutzung laden Sie das Repository-ZIP oder `YALDONIAN.md` herunter und fügen Sie die Datei zum Chat hinzu. Ein dauerhaftes Gedächtnis zwischen Chats ist nicht zugesichert.

## Data and status

The lexicon contains 10,000 records and the expression list 1,000 records. A/B entries retain their evidence labels; uncertain readings are C; coined vocabulary and expressions are D. Many D words are systematic compounds and derivatives, not 10,000 independent roots. See [the grammar](docs/grammar.md) for the observed patterns and the new working word-formation conventions.

The owner states that the supplied package was created jointly with ChatGPT and has authorized this public repository update. Original song and news texts remain local QA material. See [RIGHTS.md](RIGHTS.md) for provenance and licensing status. No license is asserted for the contents at this time.

## Updates and local checks

Check `manifest.json` and `CHANGELOG.md` before updating. For reproducible local builds, use Python 3 and the standard library:

```sh
python scripts/build.py
python scripts/validate.py
python -m unittest discover -s tests
```
