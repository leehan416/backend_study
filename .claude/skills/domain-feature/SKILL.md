---
name: domain-feature
description: "Workflow for building and changing domain APIs in backend-study. Always use it when a request, in any language, adds, changes, or reworks domain code under app/: 'build book CRUD', 'add a user domain', 'one more endpoint', 'change the service', 'apply the review and redo it', 'continue and improve it'. Do not use it for conceptual questions or for work that only touches CORS, the logger, or settings."
---

# Domain Feature Development

**Execution mode:** sub-agent. The main agent implements; only the review goes to `api-reviewer`, because an implementer reviewing their own work repeats the same mistaken assumptions.

## Layers

Read `docs/architecture.md` before implementing. It is the single source for layer responsibilities, dependency direction, and where each rule belongs. In short: business rules live in `model.py`, `service.py` coordinates use cases, and `router.py` turns domain exceptions into HTTP responses.

- Include new domain routers in `v1_router` in `app/middleware/router.py`. Keep `main.py` to the single `setup(app)` line.
- Put environment values in `app/middleware/settings.py` and update `.env.example` with them.
- Do not use `else`, including ternaries. Use early returns or guard clauses. `.claude/hooks/no_else.py` enforces this.
- Get loggers with `logging.getLogger("<domain>")`. The name fills the domain field of each log line.

## Steps

1. **Check the current state**: Read `git status` and the target domain's files. The user edits files between turns, so do not rely on earlier conversation for their contents. If code already exists, change only what was requested.
2. **Settle decisions**: Ask only about choices that the code gives no basis for and that are hard to reverse, such as deleting or reshaping stored data. Otherwise take the default and tell the user.
3. **Implement**: Work in the order model → repository → service → schemas → router, filling in only the files needed. Follow the `clean-code` skill while writing. When a model changes, create a migration, read it, and apply it. Update the bounded context table in `docs/architecture.md` when a domain or aggregate changes.
4. **Verify by running**: Add or update `tests/test_<domain>.py` and run `uv run python -m unittest`. Start the server and send real requests, both successful and failing (missing ID, invalid input). Keep `test_main.http` in line with the current paths.
5. **Review**: Call `Agent(subagent_type: "api-reviewer", model: "opus")` with the target domain path and the requirements. Do not pass your intent or conclusions. Skip this for typo-level changes.
6. **Apply and report**: Fix the valid findings and repeat step 4. Report what changed, which checks actually ran, and what remains, in the user's language. Commit only when the user says so.

## Error handling

- If the server does not start, fix the cause before moving on to review.
- If the review agent fails, retry once. If it fails again, report that the review was not done.

## Test scenarios

- **Normal**: "Build book CRUD" → implement each layer → check requests to `/api/v1/books` → review → report
- **Error**: Fetching a missing book returns 500 → caught in step 4 → change it to 404, verify again, then review
