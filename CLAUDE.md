# backend-study

FastAPI study project: SQLAlchemy ORM on SQLite, Alembic migrations.

- Run: `uv run uvicorn main:app --reload` (with a `.env`: `uv run --env-file .env ...`)
- Apply migrations: `uv run alembic upgrade head`
- Create a migration: `uv run alembic revision --autogenerate -m "<message>"`
- Lint: `uv run ruff check .`
- Test: `uv run python -m unittest`

## Read first

The architecture document is imported below. Read all of it before changing any code, and follow it. If a request conflicts with it, say so before implementing.

@docs/architecture.md

## Harness: domain API development

**Goal:** Build every domain with the same layered structure, and finish only after verifying it with real requests.

**Trigger:** Use the `domain-feature` skill for any request to add, change, or rework a domain or endpoint. Answer simple questions directly.

**Documents:**
- Write harness documents (`CLAUDE.md`, `.claude/`, `docs/`) in English. Reply to the user in their language.
- Size limits: `CLAUDE.md` 30 KB, every other harness document 14 KB. `.claude/hooks/doc_size.py` enforces this.
- Record harness changes in `docs/harness-changelog.md`, not here.
