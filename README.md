# Retro Atlas

Engineer-focused learning platform that turns real postmortems into structured incident knowledge and interactive replay. Learners browse curated incidents, drill into what happened, and replay the resolution to compare their decision chain against the canonical one.

## Repo layout

```
apps/
  api/                     FastAPI + SQLAlchemy + Alembic + pgvector
  web/                     Next.js 15 App Router (TS) + Tailwind
services/
  etl/                     Prefect 3 flows: sources → normalize → upsert → embed
infra/db/                  pgvector + pg_trgm bootstrap
mock-ui/                   Original static MVP (kept as reference, still on GH Pages)
scripts/                   Legacy Node ingest (superseded by services/etl)
```

## Architecture

- **API** — Python 3.12 + FastAPI. Reads/writes Postgres. Exposes `/incidents`, `/simulators`, `/simulators/{id}/runs`, `/health`, `/ready`. OpenAPI at `/openapi.json`.
- **ETL** — Python 3.12 + Prefect 3. Adapters fetch from external postmortem sources (`danluu/post-mortems`, `icco/postmortems` today; more via the source registry). Normalizes → dedupes → upserts to Postgres. Optional pgvector embedding for semantic search (feature-flagged).
- **Web** — Next.js 15 + Tailwind. Server components render incident detail; client components drive the list filter panel and simulator replay.
- **DB** — Postgres 16 + `vector` + `pg_trgm`.
- **Deploy** — Railway (API + ETL + DB); Vercel-compatible for the web (or Railway static). Legacy mock-ui still deploys to GitHub Pages.

## Run locally

Requires: Docker, Node 22+ (CI runs Node 24), pnpm 9, Python 3.12, `uv`.

```bash
pnpm install
uv sync --all-packages

docker compose up -d --build       # db + api + etl + prefect + web
make seed                          # load mock-ui/data/*.json into Postgres via API
```

- Web: <http://localhost:3000>
- API: <http://localhost:8000> · OpenAPI at `/openapi.json`
- Prefect UI: <http://localhost:4200>

Trigger the ETL manually (once the DB is up and Prefect server is running):

```bash
docker compose run --rm etl python -m retro_atlas_etl.flows
```

## Contributing

Every change starts as an issue and ends as a PR that references it. See `CLAUDE.md` for the full delivery loop and hooks.

- Branch prefixes: `feat/`, `fix/`, `hotfix/`, `chore/`.
- Conventional commits (release-please drives versioning).
- CI gates: lint, tests, security. Green required before merge.

## Backlog

The delivery plan is tracked as GitHub epics + sub-issues (see the "Epic" issue type). The initial epics cover:

- Postmortem sourcing pipeline (adapters, quality scoring, source-confidence metadata)
- Rich incident model (impact details, learnings, system-design annotations)
- Simulator authoring & curation
- Search & retrieval (full-text + semantic via pgvector)
- User auth & progress tracking
- Team/org dashboards + export APIs
