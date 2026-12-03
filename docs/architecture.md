# Architecture

Each domain has its own folder, and business rules live in the domain model. The design follows DDD, reduced to fit this project. See [Simplifications](#simplifications) for what was left out.

This document is the standard for layer rules. The `domain-feature` skill and the `api-reviewer` agent follow it.

## Structure

```
main.py               creates the app and calls setup(app)
alembic.ini           Alembic config (the DB URL comes from settings.py)
migrations/           env.py and versions/
.data/                local DB and logs (git-ignored, created on startup)
app/
  middleware/         app assembly and shared infrastructure (no domain rules)
    setup.py          setup(app)
    router.py         mounts domain routers under /api/v1
    database.py       Base, engine, SessionLocal (no FastAPI)
    deps.py           SessionDep for routers
    cors.py  logger.py  settings.py
  common/             shared kernel: BaseEntity (no domain rules)
    model.py
  <domain>/           one bounded context = one folder (e.g. book)
    router.py  schemas.py  service.py  model.py  repository.py
```

## Layers

| DDD layer | File | Responsible for | Keep out |
|-----------|------|-----------------|----------|
| Presentation | `router.py` | Paths, status codes, turning domain exceptions into HTTP responses | Business rules, queries |
| Presentation | `schemas.py` | Pydantic request/response models, input format validation | Business rules |
| Application | `service.py` | Running a use case: load → ask the model to act → save | Rules the model can decide alone, HTTP, queries, `commit()` |
| Domain | `model.py` | Entities, value objects, business rules, domain exceptions | FastAPI, request/response schemas, sessions |
| Infrastructure | `repository.py` | Saving and loading domain models through the session | Business rules, HTTP exceptions, `commit()` |

## Dependency direction

```
router ──> service ──> repository ──> model
   │          └─────────────────────> model
   ├──> schemas
   └──> model (response conversion, domain exceptions)
```

- Never import against the arrows. `model.py` imports no other file from its own domain.
- `router.py` does not call `repository.py`.
- `service.py` does not know `schemas.py`. The router takes values out of the schema and passes them on.
- Every domain may import `app/common`. `app/common` never imports a domain.
- `model.py` gets `BaseEntity` from `app/common/model.py` and imports nothing from `app/middleware`. `router.py` imports only `SessionDep` from there.

## Request flow

1. `schemas.py` validates the input format. FastAPI returns 422 if it is wrong.
2. The router receives a `SessionDep` and calls the service with the session and plain values.
3. The service loads models through the repository and calls their methods.
4. The model checks its rules and changes its own state. It raises a domain exception when a rule is broken.
5. The service saves through the repository and returns the model.
6. The router converts the model to a response schema. It raises `HTTPException` for domain exceptions, with status codes such as 404 or 409.
7. `get_session` commits before the response is sent, or rolls back if an exception was raised.

## Where a rule belongs

| Question | Place |
|----------|-------|
| Is it about the request format, such as type or length? | `schemas.py` |
| Can it be decided from the state of one object? | `model.py` |
| Does it need other data to be loaded, such as a duplicate check? | `service.py` |

A rule that must hold however the object is created belongs in the model, even if a schema also checks it. Schemas only guard HTTP requests. Back uniqueness and references with database constraints as well, because a check in the service can race with another request.

## Model

- **Entity**: identified by its ID. It stays the same thing when its values change. Change state through methods that name the intent.
- **Value object**: equal when its values are equal. Replace it instead of changing it. Create one only when it carries validation or behavior; otherwise use a built-in type.
- **Aggregate**: a group that must stay consistent together. Outside code reaches it only through the root entity, and there is one repository per root.

## Database

- Entities inherit `BaseEntity` from `app/common/model.py`, which provides `id` (UUIDv7), `created_at`, and `updated_at`. Type IDs as `uuid.UUID` in paths, schemas, and foreign keys. Do not redeclare or set them by hand. Times are naive server-local time.
- Every `app/*/model.py` is loaded by `migrations/env.py`, so new tables are found automatically.
- One session and one transaction per request. `get_session` in `deps.py` commits or rolls back; routers, services, and repositories never call `commit()`.
- Repositories call `session.flush()` after adding or changing rows, so generated IDs and constraint errors appear while the service can still handle them.
- Raise on failure. Returning an error response instead of raising commits the changes made so far.
- Change the schema only through Alembic migrations, never `create_all()` (except for in-memory test databases). Read an autogenerated migration before applying it: a rename shows up as drop and add, which loses data.
- `DATABASE_URL` selects the database. The default is `.data/app.db`.

## Between domains

- Do not hold objects from another domain. Refer to them by ID. A foreign key column names the table as a string (`ForeignKey("book.id")`), so no model import is needed.
- To use another domain's behavior, call its `service.py`. Do not use its `repository.py` or `model.py`.
- If two domains need to call each other, treat it as a sign that the boundary is wrong and redraw it.

## Simplifications

| Left out | Current approach | Introduce when |
|----------|------------------|----------------|
| Repository interfaces | The service uses the implementation directly | A second implementation is needed |
| Separate domain and ORM models | One class in `model.py` serves as both | The table structure gets in the way of expressing domain rules |
| Async database access | Sync sessions in `def` endpoints | Concurrent load is limited by the thread pool |
| Domain events, CQRS | Direct function calls | A requirement appears that direct calls cannot meet |

## Bounded contexts

| Context | Path | Aggregate root | Status |
|---------|------|----------------|--------|
| book | `/api/v1/books` | `Book` | Create, list, read one, update, delete |

Update this table when adding a domain or deciding on an aggregate.
