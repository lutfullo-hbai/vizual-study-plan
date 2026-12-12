# Visual Academy

Interaktiv AI muhandislik platformasi. Maqsad: HumbleBeeAI roadmap mavzularini vizual, bosqichma-bosqich va amaliy tarzda o'rgatish.

## Hozirgi holat (M0 skeleton)

- `apps/web` — Next.js (TypeScript) landing skeleton
- `apps/api` — FastAPI health endpoint (`/health/live`, `/health/ready`)
- `postgres`, `redis` — docker-compose servislar
- `content/`, `packages/`, `docs/`, `infra/` — monorepo skeleti

## Tez start

```bash
cp .env.example .env
make up
```

Servislar:

- Web: http://localhost:3000
- API: http://localhost:8000/health/live
- API v1 health: http://localhost:8000/api/v1/health/live

## Asosiy buyruqlar

```bash
make up
make down
make logs
make migrate
make test
make lint
make format
make openapi
```

## Repo tuzilmasi

```text
apps/
  api/      # FastAPI (Clean Architecture)
  web/      # Next.js
packages/   # scenes, ui, content-schema, api-client
content/    # dars kontenti (MDX + scene.json + quiz.yaml + practice.py + glossary.yaml)
infra/      # infra fayllar
docs/       # ADR va hujjatlar
```

## Workflow

- `feat/*` / `fix/*` -> PR -> `dev` -> `prod` -> `main`
- `main/prod/dev` ga to'g'ridan push yo'q
- Commit: Conventional Commits

Batafsil: `AGENTS.md` va `Visual Academy — To'liq loyiha rejasi.md`.
