# ghorgs-core — Package Agent Context

**Package**: `ghorgs-core` v0.1.0 → v0.2.0
**Language**: Python 3.11
**Build tool**: Poetry
**Repository**: `GHORGS-OF/ghorgs-core`; historical development paths are not required checkout locations
**Active milestone**: v0.2.0 — Name Radar

---

## When Working Here

You are in the `ghorgs-core` Python package. Core conventions:

- **Poetry** manages everything: `poetry run pytest`, `poetry run python -m ghorgs_core`
- **mypy --strict** enforced — all new code needs full type annotations
- **Line length 100** (ruff + black configured in `pyproject.toml`)
- **asyncio throughout** — all I/O code is async/await
- **Extend, don't create** — add to existing modules; do not create new source files unless the abstraction layer genuinely demands it

---

## Architecture (3 abstraction layers)

```
src/ghorgs_core/
├── resources/      ← Domain models
│   ├── base.py     ← Abstract Resource[T]
│   └── org.py      ← Organization (concrete)
├── providers/      ← Data sources
│   ├── base.py     ← Abstract Provider[R]
│   └── github_rest.py  ← GitHubRESTProvider (concrete) ← ACTIVE DEVELOPMENT
├── storage/        ← Persistence
│   ├── base.py     ← Abstract Storage
│   └── sqlite.py   ← SQLite (CRUD implementation; filtering pending)
└── server/         ← FastAPI app
    ├── app.py
    └── routes/orgs.py
```

---

## What Was Built on 2026-03-12

`GitHubRESTProvider.check_name_availability_bulk(names: list[str]) -> dict[str, bool]`

- Single GraphQL POST to `https://api.github.com/graphql`
- Uses `repositoryOwner(login:)` aliases — catches user accounts AND orgs (REST `/orgs/` misses users)
- 1–50 names per call, normalized and validated; successful null = no owner found
- GraphQL errors, missing aliases and malformed results raise RuntimeError
- Lookup absence is not a guarantee of registration eligibility
- Raises `ValueError` for empty list, >50 names, or missing token
- Uses bearer auth for GraphQL and Bearer auth for REST
- Separate `graphql_client` instance (not the REST base-URL-anchored `client`)
- 5 new tests in `tests/test_github_rest.py` — all passing

---

## Milestone v0.2.0 "Name Radar" — Epic Tracker

| # | Epic | Status |
|---|------|--------|
| E1 | Core availability engine | ✅ shipped |
| E2 | CLI: `--file words.txt` + stdin pipe | 🔲 next |
| E3 | Results persistence (`--output results.json`, `--available-only`) | 🔲 backlog |
| E4 | Rate-limit awareness (chunk >50 lists, expose `rateLimit.remaining`) | 🔲 backlog |

**Name Radar milestone delivery:** E2 remains pending. Bounded bug fixes and documentation corrections may ship on their own feature branches with verification.

---

## Running Tests

```bash
cd OF/DarienSirius/__/dev/packages/ghorgs-core
poetry run pytest tests/ -v

# HTTP response json()/raise_for_status() mocks are synchronous.
# Consult current verification receipts rather than historical pass counts.
```

---

## Label Convention for Issues Against This Package

```bash
--label "agent:aether,host:OTTOBOT,python"
```

---

## Key Dependencies

| Package | Version | Role |
|---------|---------|------|
| `httpx` | ^0.26 | Async HTTP — REST + GraphQL clients |
| `fastapi` | ^0.109 | Server framework |
| `pydantic` v2 | ^2.5 | Settings and models |
| `pytest-asyncio` | ^0.23 | Async test runner |

## Language versus package version

Ghorginese language/design/specification 1.0 does not promote this package or its
protocols to 1.0. Its 0.1.0 package and 0.2.0 milestone remain independent.
