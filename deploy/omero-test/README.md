# Starpon / Yaldonian service on `omero-test`

The Compose stack contains a FastAPI OpenAI-compatible API, PostgreSQL with pgvector, and Open WebUI. Only Apache-facing loopback ports are published; PostgreSQL has no host port. The public homepage is the standalone Starpon chat served by the API; Open WebUI remains bound to loopback and is not exposed through the public Apache vhost. Qwen4 chat uses the existing OpenWebUI test API, Qwen3 chat uses Marvin, and Qwen3-Embedding supplies retrieval vectors. The server does not host model weights.

## Endpoints

- Public chat without account: `https://jachat.kiwis.hrz.uni-bonn.de/`
- API: `https://jachat.kiwis.hrz.uni-bonn.de/v1/`
- API models: `GET /v1/models`; chat: `POST /v1/chat/completions`; translation: `POST /v1/translate`; embeddings: `POST /v1/embeddings`
- Health: `/health`
- Public chat without account: `/` (nickname only, conversation kept in browser memory); `/public/` remains an alias.
- Read and translate public links: chat accepts article URLs; authenticated API also provides `POST /v1/read-url` and `POST /v1/translate` with `url` instead of `text`.
- News: `POST /public/news` for the public UI and authenticated `POST /v1/news/briefing` for API clients.

## Public chat and news feeds

The public chat is the site homepage and is separate from Open WebUI. It rate limits requests per client IP and caps message size and link count. The chosen nickname is not used as an account identifier or forwarded as prompt context; no chat history is stored by this application. Messages and requested link contents are sent to the configured model provider to generate a response.

News uses only RSS/Atom URLs explicitly configured in `NEWS_FEED_URLS`, separated by semicolons. Leave it empty until the source's terms permit automated processing and public summaries. Reuters/LSEG content needs the relevant license and rights; no Reuters feed is bundled or scraped. Users can still submit a public article URL directly for reading or translation. Paywalls are not bypassed.

The translation endpoint accepts `text`, optional `context` (disambiguation only, not translated), `source_language` (`Russian`, `English`, `German`, `Yaldonian`, or `auto`), `target_language` (defaults to `Yaldonian`), `mode` (`strict`, `creative`, or `song`), `register`, and `model` (`starpon-qwen4` or `starpon-qwen3`). It returns a `translation` string with the resolved language and model. Open WebUI signup remains disabled and its UI is not routed through the public vhost.

## Prepare credentials

Copy `.env.example` to `.env`; set random passwords and the existing OpenWebUI API key from the authorized secret store. Never put secrets in Git or command arguments. Keep `.env` mode `0600`. The configuration example contains no real keys. `OPENWEBUI_IMAGE` is pinned to a release tag and should be upgraded deliberately.

## TLS and DNS

`apache-jachat.conf` creates a dedicated vhost and uses a self-signed certificate with the hostname SAN. Browsers will warn until the certificate is trusted. For public access without that warning, install an HRZ-approved certificate covering `jachat.kiwis.hrz.uni-bonn.de` before opening access. DNS resolves to `omero-test`.

## Importing language data

The Ansible deployment starts `starpon-index.service` after the API and database. It imports only public lexicon/expression shards and embeds in small batches; QA source texts are excluded. The job resumes after failure by skipping rows that already have embeddings. Monitor it with `journalctl -u starpon-index.service -f`; check status with `systemctl status starpon-index.service`.

## Access procedure

Use the existing HRZ central helper in `/home/szerr/projects/marvin/ansible-user-control` as documented by `znunykb/ansible/README.md`: SSH as `hrzuser`, then Ansible `su_sudo` as `ansible-deploy`. `start.sh` selects the host and enables a temporary sudo window; `ansible-deploy-access.sh` reports or revokes the window. The deploy script leaves the window active so installation and long index setup can be completed; revoke it explicitly after all work is done. This package does not bootstrap accounts or enable sudo automatically.

## Operational limits

The host had about 20 GB free disk in the read-only inspection. PostgreSQL vectors for all language records and Open WebUI chat data will grow; monitor storage. Qwen4 remains on the existing remote endpoint. Back up the `starpon-db` and `starpon-webui` volumes before upgrades.
