# Retro Atlas — Project Conventions

> Engineer-focused learning platform that turns real postmortems into structured incident knowledge and interactive replay. Stack: Python 3.12 (FastAPI + Prefect) + Next.js 15 (TS). Deploy target: Railway (API + ETL + Postgres) with Vercel-compatible static export for the web.
> North-star: incidents surfaced and replayed per learner per week.

> **For Claude:** This file is the contract. Read it once, follow it, don't re-read unless something changes. Keep diffs small. Don't invent process the project doesn't have. When a fact here conflicts with code, the code wins — flag the drift.

---

## Skills (must-use)

- **`frontend-design`** — any work under `apps/web/**` (Next.js UI, Tailwind, components).
- **`verify`** — before committing a nontrivial change, run the affected flow end-to-end.
- **`skill-creator`** — when codifying a new repeatable workflow into a skill.
- Reach for a skill **before** writing code for the task it covers.

## Essential tools (the delivery loop)

| Concern | Tool | One-liner |
|---|---|---|
| Lint + format (Python) | `ruff` | single fast binary; config in root `pyproject.toml` |
| Lint (TS) | `next lint` | run per-package via `pnpm --filter web lint` |
| Test (Python) | `pytest` | markers: `unit` (fast, no net) / `integration` (DB) |
| Test (TS) | `vitest` | co-located `*.test.ts(x)`; jsdom env |
| Coverage | `pytest-cov` | `fail_under=60` in root `pyproject.toml` (single source) |
| Releases | **release-please** | reads conventional commits → version + CHANGELOG |
| Tracking | **GitHub Projects + Issues** | epics, sub-issues, PR linkage |
| Orchestration (ETL) | **Prefect 3** | scheduled + on-demand flows in `services/etl` |

## Repo layout (monorepo)

```
apps/
  api/                     # FastAPI + SQLAlchemy + Alembic + pgvector
  web/                     # Next.js 15 App Router + Tailwind
services/
  etl/                     # Prefect flows: sources → normalize → upsert → embed
infra/
  db/init.sql              # pgvector + pg_trgm on bootstrap
mock-ui/                   # original static MVP (kept for reference, still deploys to Pages)
scripts/                   # legacy Node ingest (superseded by services/etl)
docker-compose.yml         # db + api + etl + prefect + web (local dev)
pyproject.toml             # root uv workspace, shared ruff/pytest/coverage config
package.json               # root pnpm workspace
```

- **Python side:** `uv` workspace (`apps/api`, `services/etl`); root `pyproject.toml` holds ruff/pytest/coverage. Per-package `pyproject.toml` only declares deps.
- **TS side:** `pnpm` workspace (`apps/web`, `packages/*`). Root `package.json` proxies dev/build/lint/test.

## Git & Branching

- **Always branch from `origin/main`** — never a stale local copy.
- **Direct pushes to `main` are blocked** (branch protection). PRs only.
- Prefixes: `feat/{slug}`, `fix/{slug}`, `hotfix/{slug}`, `chore/{slug}`.
- Issue-linked work: `feat/issue-{N}-{slug}`.
- Before pushing, check for a dead branch: `gh pr list --head <branch> --json state`. If merged/closed, cut a fresh branch.
- **Conventional commits** (release-please depends on these): `feat:` → minor, `fix:`/`perf:` → patch, `chore:/ci:/build:/test:/docs:/refactor:` → no bump. `feat!:` / `BREAKING CHANGE:` → as configured.

## Planning: Epic → Issue → Branch → PR

Every change starts as an Issue and ends as a PR that references it.

- **Epic** = umbrella issue grouping related work (GitHub sub-issues). Closes automatically only when every sub-issue is closed. Use for anything spanning multiple PRs.
- **Work item** = standalone Issue. Lives alone or under an Epic depending on scope.
- Flow:
  1. File Issue (use `.github/ISSUE_TEMPLATE`), set `area:*` / `priority:*` / `effort:*` labels, attach to Epic + milestone if applicable.
  2. Branch with the matching prefix.
  3. Implement: one logical change per commit, each with a test. Conventional-commit subjects.
  4. Open PR with **`Closes #{N}`** in the body → auto-closes the Issue on merge and moves its board card. For an epic sub-issue, also reference the epic.
  5. Merge → deploy + release-please opens/updates the release PR.
- **No epic/issue content in local markdown.** It lives in the Issue body — not loose `*.md` in the tree.

## CI Gates (`.github/workflows/*.yml`)

Parallel merge gates on PR-into-`main` and push-to-`main`. Protect `main`; require all to pass before merge.

- `lint.yml` — `ruff check .` + `pnpm -r --if-present lint` on `--all-files`.
- `test.yml` — `pytest apps/api services/etl` + `pnpm -r --if-present test`. Path-filtered so an api-only PR doesn't run web tests.
- `security.yml` — `gitleaks` + `pip-audit` + `pnpm audit`. Fails on high/critical.
- `release-please.yml` — opens/updates the release PR from conventional commits.
- `deploy-pages.yml` — legacy: still deploys `mock-ui/` to GitHub Pages while the new UI stabilises.

## Releases (release-please)

`release-please-config.json` + `.release-please-manifest.json` at root. Merging the release PR tags + publishes the GitHub Release.

- **Version + CHANGELOG are owned by release-please.** Never hand-edit `version` field, the manifest, or `CHANGELOG.md`.

## Deployment (Railway + Supabase)

- Auto-deploy on merge to `main` via Railway's GitHub integration. One Railway project, one service per app (`api`, `etl`, `web`). Postgres + Auth are provided by **Supabase** (managed) — point `DATABASE_URL` at the Supabase pooler and enable `vector` + `pg_trgm`. A Railway Postgres plugin is the local/alt option.
- Ops via `railway` CLI: `status`, `logs --deployment <service>`, `variables [--set K=v]`, `run <cmd>`, `up --detach`.
- Env vars live in Railway project settings and mirror `.env.example`. Secrets never committed.
- Same container image across environments — only env vars differ.

## Architecture

- **Runtime:** Python 3.12 for API + ETL; Node 24 for web build; Postgres 16 + pgvector for storage.
- **Key deps:** FastAPI, SQLAlchemy 2, Alembic, pgvector, psycopg[binary], PyJWT, Prefect 3, Next.js 15, React 19, Tailwind 3, `@supabase/ssr`.
- **Storage:** Postgres with `vector` (embeddings) + `pg_trgm` (fuzzy title search) — Supabase Postgres in hosted envs, local docker-compose for offline dev. Access through `apps/api/app/db.py` for the API and `services/etl/retro_atlas_etl/upsert.py` for ETL — never raw queries in business logic.
- **Auth:** Supabase (GoTrue), email + Google. Web owns the session (`@supabase/ssr` clients in `apps/web/lib/supabase/*` + `middleware.ts`). API verifies the HS256 JWT in `apps/api/app/auth.py` (`get_optional_user`) and attributes runs to `user_ref`. Auth is optional — absent `SUPABASE_JWT_SECRET` / `NEXT_PUBLIC_SUPABASE_*`, everything runs anonymous.
- **Components (execution order):**
  1. `services/etl/retro_atlas_etl/sources/*` — one adapter per external source (danluu, icco). Emit `RawIncident`.
  2. `services/etl/retro_atlas_etl/normalize.py` — dedupe + fill defaults → `NormalizedIncident`.
  3. `services/etl/retro_atlas_etl/upsert.py` — idempotent upsert into `incidents` (conflict on `source_url`).
  4. `services/etl/retro_atlas_etl/embeddings.py` — optional pgvector embedding for semantic search (feature-flagged).
  5. `apps/api/app/main.py` → routes: `/incidents`, `/simulators`, `/simulators/{id}/runs`, `/me`, `/health`, `/ready`.
  6. `apps/web/app/*` — list page, incident detail, simulator flow, `/login` + `/auth/callback`. Browser uses `NEXT_PUBLIC_API_BASE_URL`; server components use `API_BASE_URL` (container-internal).
- **Config:** `.env.example` at root; `apps/api/app/config.py` + `services/etl/retro_atlas_etl/config.py` load env via `pydantic-settings`. No hardcoded thresholds — everything reads from settings. Supabase creds are optional; `NEXT_PUBLIC_*` are inlined at web build time.

## Key Commands

```bash
# one-time
pnpm install && uv sync --all-packages

# local dev — full stack
docker compose up -d --build       # db + api + etl + prefect + web
make seed                          # load mock-ui/data/*.json into Postgres
# ↳ web: http://localhost:3000 · api: http://localhost:8000 · prefect: http://localhost:4200

# per-service dev
make api-dev                       # uvicorn --reload against local Postgres
make etl-dev                       # run Prefect flow once locally
make web-dev                       # next dev

# quality
make lint                          # ruff + biome/eslint
make test                          # pytest + vitest
uv run ruff format .               # autoformat Python
```

## Conventions

- **Secrets:** env vars only, never committed. Every required var listed in `.env.example`.
- **Naming:** snake_case in Python; camelCase in TS; kebab-case filenames in web. Module names match concepts.
- **Single source of truth:** thresholds/defaults in `app/config.py` (API) or `retro_atlas_etl/config.py` (ETL), never duplicated in code.
- **Datetime:** always timezone-aware UTC. In Python, `datetime.now(UTC)`; in Postgres, `TIMESTAMPTZ`.
- **IDs:** UUID strings for internal entities (runs); stable slugs for public entities (incidents, simulators). External integer/uuid IDs from sources are preserved in `source_id`/`external_uid`.
- **API contract:** the FastAPI-generated OpenAPI at `/openapi.json` is the source of truth for shapes. TS types in `apps/web/lib/types.ts` mirror it by hand for now — TODO: generate them.

## Anti-patterns (don't)

- Tests pinned to "today's date" → use relative dates. Tests named after a bug → test the module, not the ticket.
- Hardcoded thresholds when `.env` / config file exists.
- Pushing to a merged branch — check `gh pr list --head <branch>` first.
- Hand-editing release-please-owned files.
- Committing files in `mock-ui/data/*.json` as the source of truth once the ETL is live — those are seed fixtures.
- Raw SQL in route handlers or components; always go through SQLAlchemy models (or `apps/api/app/scripts/seed.py`-style scripts).
- Risk-bearing changes without analyse-first + a regression test that fails on the old code.

## Working with Claude (token + context hygiene)

- Plan before editing risk-bearing paths (Alembic migrations, ETL upsert logic, simulator scoring); present root cause + fix, await confirmation.
- Make the smallest diff that solves it. Don't refactor unasked.
- Don't re-read this whole file or large files repeatedly — read targeted ranges.
- Prefer `grep`/targeted reads over dumping entire files into context.
- Ask only when blocked; otherwise infer from this file and proceed.

## TODOs left for the maintainer

- Confirm Railway project name and set `RAILWAY_PROJECT_ID` in CI secrets.
- Wire release-please: add `release-please-config.json` + `.release-please-manifest.json` at repo root.
- Decide when to retire `mock-ui/` (currently still deploys to Pages so demos keep working).
- Add `.github/ISSUE_TEMPLATE/*.md` (epic + work item) — first pass added programmatically.
- Enable branch protection on `main` (require CI + review).
