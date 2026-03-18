# ghorgs-core

**GitHub**: [GHORGS-OF/ghorgs-core](https://github.com/GHORGS-OF/ghorgs-core)
**Version**: 0.1.0 → 0.2.0 (Name Radar milestone in progress)
**Part of**: [GHORGS control plane](https://github.com/GHORGS-OF/DarienSirius)

Core library for GitHub organization name normalization and bulk availability checking.
The canonical tool for querying whether a GitHub org/user name is available — with
correct client-side slug normalization so you never get a false "available" from emoji
or unicode inputs.

## Key Features

- **`github_slug(name)`** — normalize any string to the slug GitHub actually stores.
  `github_slug("🚄TRAIN🚄OF🚄")` → `"train-of"`. No false availablity from emoji.
- **`check_name_availability_bulk(names)`** — single GraphQL call checks up to 50 names.
  Normalization applied by default.
- **`expand_pattern("{A..Z}-is-for")`** — brace-range expansion for batch name generation.
- **`check-names.py` CLI** — bulk availability checker with `--expand`, `--show-slug`,
  `--literal` flags. Integrates with `gh auth token` automatically.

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
expand_pattern("{A..Z}-is-for")  # → ["a-is-for", ..., "z-is-for"]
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

# Check name availability (slug-normalized by default)
poetry run python path/to/check-names.py train rocket "🎸rock🎸"

# Show what slugs your inputs normalize to (no API call)
poetry run python path/to/check-names.py --show-slug "TRAIN-OF" "🚄TRAIN🚄"

# Expand a range and check all
poetry run python path/to/check-names.py --expand "{A..Z}-is-for"
```
- ✅ `check_name_availability_bulk` — GraphQL bulk name availability (v0.2.0)
- 🚧 Provider implementations (stubs)
- 🚧 Storage implementations (stubs)
- ✅ Minimal FastAPI server

For agent-specific context (conventions, active milestone, test status), see [`AGENTS.md`](./AGENTS.md).

## License

MIT
