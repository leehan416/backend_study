# Harness Change Log

| Date | Change | Target | Reason |
|------|--------|--------|--------|
| 2026-12-03 | Initial setup | All | - |
| 2026-12-03 | Translated to English | All | User request |
| 2026-12-03 | Added a hook that bans `else` | hooks/no_else.py, settings.json, domain-feature | User request |
| 2026-12-03 | Added a `ruff check` hook | settings.json, pyproject.toml | User request |
| 2026-12-03 | Moved layer rules to `docs/architecture.md` and aligned them with DDD | domain-feature, api-reviewer, CLAUDE.md | User request |
| 2026-12-03 | Added SQLAlchemy and Alembic rules | architecture.md, domain-feature, api-reviewer, CLAUDE.md | User request |
| 2026-12-03 | Rewrote the architecture document in English and imported it into CLAUDE.md | architecture.md, CLAUDE.md | User request |
| 2026-12-03 | Added document size limits (main 30 KB, supporting 14 KB) | hooks/doc_size.py, settings.json | User request |
| 2026-12-03 | Added the `open-code-review-delegate` skill (alibaba/open-code-review, unmodified) | skills, api-reviewer | User request |
| 2026-12-03 | Added the `clean-code` skill (davila7/claude-code-templates, adapted to Python) | skills, domain-feature | User request |
| 2026-12-03 | Moved the commit from the service to `get_session` | architecture.md | User request |
| 2026-12-03 | Added the `app/common` shared kernel and `BaseEntity` rules | architecture.md | User request |
| 2026-12-03 | Changed the `BaseEntity` primary key to UUIDv7 | architecture.md | User request |
| 2026-12-03 | Added unit tests to the verification step | domain-feature, architecture.md, CLAUDE.md | User request |
