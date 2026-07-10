.PHONY: help setup up down logs api-dev etl-dev web-dev seed migrate lint test fmt

help:
	@echo "Retro Atlas — dev targets"
	@echo "  setup       install node + python deps for all workspaces"
	@echo "  up          docker compose up -d (db, api, web, etl, prefect)"
	@echo "  down        docker compose down"
	@echo "  logs        tail all container logs"
	@echo "  api-dev     run FastAPI dev server locally"
	@echo "  etl-dev     run Prefect flow locally against local DB"
	@echo "  web-dev     run Next.js dev server"
	@echo "  seed        load mock JSON into local Postgres via API seed script"
	@echo "  migrate     apply Alembic migrations"
	@echo "  lint        run ruff + biome across the monorepo"
	@echo "  test        run pytest (api, etl) + vitest (web)"
	@echo "  fmt         autoformat"

setup:
	pnpm install
	uv sync --all-packages

up:
	docker compose up -d --build

down:
	docker compose down

logs:
	docker compose logs -f --tail=100

api-dev:
	cd apps/api && uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

etl-dev:
	cd services/etl && uv run python -m retro_atlas_etl.flows

web-dev:
	pnpm --filter web dev

seed:
	cd apps/api && uv run python -m app.scripts.seed ../../mock-ui/data

migrate:
	cd apps/api && uv run alembic upgrade head

lint:
	uv run ruff check .
	pnpm -r --if-present lint

test:
	uv run pytest apps/api services/etl -m "unit or integration"
	pnpm -r --if-present test

fmt:
	uv run ruff format .
	uv run ruff check --fix .
	pnpm -r --if-present format
