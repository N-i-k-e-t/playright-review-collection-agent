# Automation Platform

An enterprise plug-and-play browser automation platform. Playwright is one worker inside a larger orchestration engine — every target website is a plugin defined in YAML + Python. The core never changes; only plugins do.

---

## Architecture

```
Plugin layer          YAML + Python — one folder per source site
       ↓
Execution engine      Generic runner — reads plugin, builds plan, executes steps
       ↓
Playwright workers    Async browser pool — stealth, session recovery, proxy rotation
       ↓
Queue + Scheduler     Redis + Celery + APScheduler — priority queues, incremental sync
       ↓
Storage pipeline      PostgreSQL + SQLAlchemy async — hash-dedup upsert, sync history
       ↓
Dashboard + API       Next.js 14 + FastAPI — live logs, job control, exports
       ↓
Observability         Prometheus + Grafana — metrics, alerts, tracing
```

Open-source references (architecture inspiration, not copied code):

| Repo | Stars | What we borrowed |
|---|---|---|
| browser-use/browser-use | 78K | Adaptive agent loop, multi-LLM browser control |
| unclecode/crawl4ai | 51K | Async pooling, proxy chains, content normalization |
| Skyvern-AI/skyvern | 21K | Vision-LLM fallback, self-healing selector logic |
| microsoft/playwright-mcp | — | MCP browser session control for VS Code |

---

## Quick start

```bash
git clone https://github.com/YOUR_ORG/automation-platform.git
cd automation-platform
bash scripts/bootstrap.sh
cp .env.example .env          # fill in DATABASE_URL, REDIS_URL
docker-compose up --build
```

Dashboard → http://localhost:3000
API docs  → http://localhost:8000/docs

---

## VS Code setup

1. Open folder in VS Code — devcontainer auto-installs Python 3.12, Node 20, Playwright Chromium.
2. Press **F5** → select **"Playwright Inspector"** to open the live browser debugger.
3. Set `PWDEBUG=1` for step-by-step mode.
4. Trace Viewer: `npx playwright show-trace trace.zip`

Recommended extensions are pre-configured in `.vscode/extensions.json`.

---

## Writing a plugin

```bash
cp -r plugins/example_reviews plugins/my_site
# Edit the 6 files:
#   plugin.yaml       — name, version, rate limits, capabilities
#   workflow.yaml     — ordered browser steps (open_url, click, extract, …)
#   selectors.yaml    — named selectors (review_button, review_card, author, …)
#   extractor.py      — implements BaseExtractor
#   normalizer.py     — implements BaseNormalizer
#   validator.py      — Pydantic V2 model for extracted records
docker-compose restart workers   # platform auto-discovers the new plugin
```

No core code changes required to add a new source.

---

## Repository structure

```
automation-platform/
├── .devcontainer/          VS Code devcontainer (Python 3.12, Node 20, Playwright)
├── .vscode/                launch.json, tasks.json, settings.json, extensions.json
├── .github/                CI/CD workflows, issue templates, PR template
├── backend/
│   ├── app/
│   │   ├── config/         Pydantic V2 settings (reads .env + config.yaml)
│   │   ├── database/       AsyncEngine, async_sessionmaker
│   │   ├── models/         Jobs, Executions, Workers, StructuredResults, SyncHistory
│   │   ├── api/routes/     jobs, workers, plugins, results, metrics, auth (SSE logs)
│   │   └── services/       job_service, plugin_service, sync_service
│   └── alembic/            Database migrations
├── workers/
│   ├── browser/            manager, stealth, session, network (route interception)
│   ├── selectors/          Self-healing registry: CSS→XPath→ARIA→text→position
│   ├── engine/             execution_engine, workflow_runner, plugin_loader
│   ├── extractors/         BaseExtractor
│   ├── normalizers/        BaseNormalizer (date, text, SHA-256 hash)
│   └── storage/            Async batch upsert pipeline (on_conflict_do_update)
├── plugins/
│   └── example_reviews/    Complete working plugin (6 files)
├── frontend/               Next.js 14 App Router dashboard
├── docker-compose.yml      Full local stack (postgres, redis, backend, workers, frontend, nginx)
├── config.yaml             Timeouts, concurrency, delays, log level
├── .env.example            All required env vars (no real secrets)
└── scripts/
    ├── bootstrap.sh        Full local setup (venv, install, migrate, seed)
    ├── start_dev.sh        Start all services with hot reload
    └── init_repo.sh        git init + first commit + prints push instructions
```

---

## Key concepts

### Self-healing selector registry

When a named selector (e.g. `review_button`) is needed, the registry tries in order:

1. CSS selector from `selectors.yaml`
2. XPath equivalent
3. ARIA role + label
4. Visible text search
5. Relative position heuristic

On success: persists the working strategy to a JSON cache.
On total failure: saves a screenshot + HTML snapshot, raises `SelectorNotFoundError` with full context, and moves to the next job.

### Incremental sync

Every extracted record receives a `content_hash` (SHA-256 of normalized fields).
Before insert: lookup by `(plugin_id, source_record_id)`.
- Not found → insert
- Found, hash matches → skip
- Found, hash differs → update + log change

### Plugin interface

Every plugin implements:

```python
async def initialize() -> None
async def validate() -> bool
async def prepare(context: BrowserContext) -> None
async def execute(page: Page) -> AsyncIterator[RawRecord]
async def extract(raw: RawRecord) -> ExtractedRecord
async def normalize(extracted: ExtractedRecord) -> NormalizedRecord
async def sync(records: list[NormalizedRecord]) -> SyncResult
async def shutdown() -> None
```

The execution engine calls these in sequence. It never imports site-specific code directly — plugins are loaded dynamically via `importlib`.

---

## API reference

| Method | Path | Description |
|---|---|---|
| POST | /api/jobs | Create a new job |
| GET | /api/jobs | List all jobs (filter by status, plugin) |
| POST | /api/jobs/{id}/pause | Pause a running job |
| POST | /api/jobs/{id}/resume | Resume a paused job |
| POST | /api/jobs/{id}/retry | Retry a failed job |
| GET | /api/jobs/{id}/logs | SSE stream of live log lines |
| GET | /api/workers | Worker health + metrics |
| GET | /api/plugins | Installed plugins |
| GET | /api/results | Query extracted records (filter, export) |
| GET | /api/metrics | Prometheus-compatible metrics |
| GET | /docs | Interactive OpenAPI documentation |

---

## Docker services

| Service | Port | Description |
|---|---|---|
| postgres | 5432 | PostgreSQL 16 |
| redis | 6379 | Redis 7 (queue + pub/sub for SSE) |
| backend | 8000 | FastAPI |
| workers | — | Celery worker pool |
| frontend | 3000 | Next.js dashboard |
| nginx | 80 | Reverse proxy |
| grafana | 3001 | Metrics dashboard |
| prometheus | 9090 | Metrics scraper |

---

## Deployment

The platform runs on any Docker-capable host.

```bash
# Scale workers
docker-compose up --scale workers=4

# Production (add to .env)
SECRET_KEY=...
DATABASE_URL=postgresql+asyncpg://user:pass@host/db
REDIS_URL=redis://host:6379/0
```

Cloud targets: Railway, Render, AWS ECS, Google Cloud Run, Azure Container Apps, DigitalOcean App Platform.

---

## Push to GitHub

```bash
bash scripts/init_repo.sh
# Follow the printed instructions:
# git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
# git push -u origin main
```

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Security issues → see [SECURITY.md](SECURITY.md).

## License

MIT — see [LICENSE](LICENSE).
