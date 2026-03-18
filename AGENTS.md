# ghorgs-core — Package Agent Context

**Package**: `ghorgs-core` v0.1.0 → v0.2.0
**Language**: Python 3.11
**Build tool**: Poetry
**Location**: `OF/DarienSirius/__/dev/packages/ghorgs-core/` (local only on `OTTOBOT` WSL2)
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
│   └── sqlite.py   ← SQLite (concrete, stub)
└── server/         ← FastAPI app
    ├── app.py
    └── routes/orgs.py
```

---

## What Was Built on 2026-03-12

`GitHubRESTProvider.check_name_availability_bulk(names: list[str]) -> dict[str, bool]`

- Single GraphQL POST to `https://api.github.com/graphql`
- Uses `repositoryOwner(login:)` aliases — catches user accounts AND orgs (REST `/orgs/` misses users)
- 1–50 names per call; null = available (`True`), any object = taken (`False`)
- Raises `ValueError` for empty list, >50 names, or missing token
- Uses `bearer` auth header (GraphQL requirement; REST uses `token`)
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

**Push condition**: E2 complete, tests passing, branch `feature/name-radar` created.

---

## Running Tests

```bash
cd OF/DarienSirius/__/dev/packages/ghorgs-core
poetry run pytest tests/ -v

# Expected: 5 new passing, ~8 previously passing
# Known: 6 pre-existing failures (AsyncMock.json() mock issue in older tests — not our code)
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
