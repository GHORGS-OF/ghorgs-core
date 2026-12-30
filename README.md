# ghorgs-core

**GitHub**: [GHORGS-OF/ghorgs-core](https://github.com/GHORGS-OF/ghorgs-core)
**Version**: 0.1.0 → 0.2.0 (Name Radar milestone in progress)
**Part of**: [GHORGS control plane](https://github.com/GHORGS-OF/DarienSirius)

Core library for GitHub organization name normalization and bulk availability checking.
The canonical tool for querying whether a GitHub org/user name is available — with
client-side slug normalization and explicit failure on GraphQL errors.
A successful null lookup means no owner was found; it does not guarantee registration eligibility.

**Version boundary:** Ghorginese language/design/specification 1.0 is defined from
the completed DarienSirius reference namespace. This package remains 0.1.0 with
the 0.2.0 Name Radar milestone in progress. Tool versions are independent.

## Key Features

- **`github_slug(name)`** — normalize any string to the slug GitHub actually stores.
  `github_slug("🚄TRAIN🚄OF🚄")` → `"train-of"`. No false availability from emoji.
- **`check_name_availability_bulk(names)`** — single GraphQL call checks up to 50 names.
  Normalization applied by default.
- **`expand_pattern("{A..Z}-is-for")`** — brace-range expansion for batch name generation.
- **Lookup validation** — normalized slugs must be 1–39 characters. Invalid input,
  GraphQL errors and incomplete results raise rather than report availability.
- **CLI distribution** — `check-names.py` is not included in this package repository;
  use the Python API here. Historical external CLI paths are not an installation contract.

## The Slug Problem

GitHub's GraphQL API matches inputs **literally**. Sending `🚄TRAIN🚄` returns "available"
even though the org `train` is taken. This library applies `github_slug()` before every
query — the same normalization GitHub applies when you type a name in the UI.

```python
from ghorgs_core.slug import github_slug, is_valid_github_name, expand_pattern
from ghorgs_core.providers.github_rest import GitHubRESTProvider

# Normalize
github_slug("🚄TRAIN🚄OF🚄")  # → "train-of"
github_slug("--is--")           # → "is"
github_slug("Hello World")      # → "hello-world"

# Bulk check (returns {name: True=available/False=taken})
async with GitHubRESTProvider(token=token) as p:
    results = await p.check_name_availability_bulk(["train-of", "rocket-of"])

# Pattern expansion
expand_pattern("{A..Z}-is-for")  # → ["A-is-for", ..., "Z-is-for"]
```

## Overview

`ghorgs-core` provides foundational abstractions for the GHORGS control plane:

- **Slug**: GitHub name normalization (empirically verified algorithm)
- **Resources**: GitHub entities (Organizations, Teams, Repos, Users)
- **Providers**: Data sources (GitHub REST API, GraphQL, local snapshots)
- **Storage**: Persistence layers (SQLite, JSON files, in-memory)
- **Server**: FastAPI-based query interface

## Architecture

```
┌─────────────┐
│   FastAPI   │  ← HTTP interface
│   Server    │
└──────┬──────┘
       │
┌──────▼──────┐
│  Resources  │  ← Domain models (Org, Team, Repo)
└──────┬──────┘
       │
┌──────▼──────────┬──────────────┐
│   Providers     │  Storage     │  ← Data sources & persistence
└─────────────────┴──────────────┘
       │
┌──────▼──────┐
│    Slug     │  ← Normalization layer (github_slug, expand_pattern)
└─────────────┘
```

## Quick Start

```bash
# Install dependencies
poetry install

# Run tests
poetry run pytest

# Use the Python API example above for normalized bulk lookup.
```
- ✅ `check_name_availability_bulk` — GraphQL bulk name availability (v0.2.0)
- GitHub REST/GraphQL provider; error handling and deployment policy remain component work
- SQLite CRUD storage; filtering remains unimplemented
- ✅ Minimal FastAPI server

For agent-specific context (conventions, active milestone, test status), see [`AGENTS.md`](./AGENTS.md).

## License

MIT
