.PHONY: up down logs build migrate revision seed import-content import-labs index-content content-lint openapi worker test lint format shell-api

COMPOSE=docker compose

up:
	$(COMPOSE) up --build

down:
	$(COMPOSE) down

logs:
	$(COMPOSE) logs -f

build:
	$(COMPOSE) build

migrate:
	$(COMPOSE) run --rm migrate

revision:
	$(COMPOSE) run --rm api alembic revision --autogenerate -m "$(m)"

seed:
	$(COMPOSE) run --rm api python -m app.scripts.seed

import-content:
	$(COMPOSE) run --rm api python -m app.scripts.import_content

content-lint:
	$(COMPOSE) run --rm --no-deps api python -m app.scripts.content_lint --content-dir /content --schema-dir /content-schemas

openapi:
	mkdir -p packages/api-client
	$(COMPOSE) run --rm --no-deps -v "$(PWD)/packages/api-client:/openapi" api \
		python -m app.scripts.export_openapi --output /openapi/openapi.json

worker:
	$(COMPOSE) up worker

import-labs:
	$(COMPOSE) run --rm api python -m app.scripts.import_labs --labs-dir /labs

index-content:
	$(COMPOSE) run --rm api python -m app.scripts.index_content

test:
	$(COMPOSE) run --rm api pytest
	$(COMPOSE) run --rm web pnpm test --run

lint:
	$(COMPOSE) run --rm api ruff check .
	$(COMPOSE) run --rm api mypy src
	$(COMPOSE) run --rm web pnpm lint

format:
	$(COMPOSE) run --rm api ruff format .
	$(COMPOSE) run --rm web pnpm format

shell-api:
	$(COMPOSE) run --rm api sh
