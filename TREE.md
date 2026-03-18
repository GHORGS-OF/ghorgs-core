# GHORGS-Core Project Tree

```
ghorgs-core/
│
├── 📄 pyproject.toml           Poetry project definition
├── 📄 README.md                Project overview
├── 📄 DEVELOPMENT.md           Development guide
├── 📄 ARCHITECTURE.md          Architecture documentation
├── 📄 CHANGELOG.md             Version history
├── 📄 PROJECT_STATUS.md        Current status
├── 📄 LICENSE                  MIT License
├── 📄 Makefile                 Development automation
├── 📄 .gitignore               Git exclusions
├── 🔧 quickstart.sh            Setup script
│
├── 📁 config/
│   └── 📄 orgs.yaml.example    Sample configuration
│
├── 📁 src/ghorgs_core/
│   ├── 📄 __init__.py          Package initialization
│   ├── 📄 __main__.py          Module entry point
│   ├── 📄 config.py            Configuration loader
│   │
│   ├── 📁 resources/           Domain Models
│   │   ├── 📄 __init__.py
│   │   ├── 📄 base.py          Abstract Resource class
│   │   └── 📄 org.py           Organization resource
│   │
│   ├── 📁 providers/           Data Sources
│   │   ├── 📄 __init__.py
│   │   ├── 📄 base.py          Abstract Provider class
│   │   └── 📄 github_rest.py   GitHub REST API provider
│   │
│   ├── 📁 storage/             Persistence
│   │   ├── 📄 __init__.py
│   │   ├── 📄 base.py          Abstract Storage class
│   │   └── 📄 sqlite.py        SQLite storage backend
│   │
│   └── 📁 server/              HTTP Interface
│       ├── 📄 __init__.py
│       ├── 📄 app.py           FastAPI application
│       └── 📁 routes/
│           ├── 📄 __init__.py
│           └── 📄 orgs.py      Organization endpoints
│
└── 📁 tests/                   Test Suite
    ├── 📄 __init__.py
    ├── 📄 conftest.py          Pytest fixtures
    ├── 📄 test_config.py       Configuration tests
    ├── 📄 test_resources.py    Resource tests
    ├── 📄 test_providers.py    Provider tests
    ├── 📄 test_storage.py      Storage tests
    └── 📄 test_server.py       Server tests
```

## File Count by Category

### Source Code (12 files)
- Core: 3 (init, main, config)
- Resources: 3 (init, base, org)
- Providers: 3 (init, base, github_rest)
- Storage: 3 (init, base, sqlite)
- Server: 4 (init, app, routes/init, routes/orgs)

### Tests (7 files)
- conftest.py (fixtures)
- test_config.py
- test_resources.py
- test_providers.py
- test_storage.py
- test_server.py
- __init__.py

### Documentation (6 files)
- README.md
- DEVELOPMENT.md
- ARCHITECTURE.md
- CHANGELOG.md
- PROJECT_STATUS.md
- TREE.md (this file)

### Configuration (6 files)
- pyproject.toml
- Makefile
- .gitignore
- quickstart.sh
- LICENSE
- config/orgs.yaml.example

**Total: 31 files**

## Lines of Code

```
Source Code:     ~1,500 LOC
Tests:           ~600 LOC
Documentation:   ~1,500 LOC
Configuration:   ~300 LOC
────────────────────────────
Total:           ~3,900 LOC
```

## Key Entry Points

### For Users
1. `README.md` - Start here
2. `DEVELOPMENT.md` - Setup guide
3. `quickstart.sh` - Automated setup

### For Developers
1. `ARCHITECTURE.md` - Design overview
2. `src/ghorgs_core/resources/base.py` - Resource abstraction
3. `src/ghorgs_core/server/app.py` - API entry point

### For Tests
1. `tests/conftest.py` - Test fixtures
2. `make test` - Run all tests

### For Deployment
1. `config/orgs.yaml.example` - Configuration template
2. `poetry install` - Install dependencies
3. `make run` - Start server

## Data Flow Visualization

```
HTTP Request
    ↓
FastAPI (server/app.py)
    ↓
Route Handler (server/routes/orgs.py)
    ↓
    ├─→ Storage (storage/sqlite.py) ──→ Cache Check
    │                                      ↓
    └─→ Provider (providers/github_rest.py) ──→ GitHub API
                                                  ↓
                                            Resource (resources/org.py)
                                                  ↓
                                            JSON Response
```

## Module Dependencies

```
server/app.py
    ├─→ server/routes/orgs.py
    │       ├─→ providers/github_rest.py
    │       │       ├─→ providers/base.py
    │       │       └─→ resources/org.py
    │       ├─→ storage/sqlite.py
    │       │       ├─→ storage/base.py
    │       │       └─→ resources/org.py
    │       └─→ config.py
    └─→ config.py
            └─→ resources/org.py
```

## Import Tree

```python
# Top-level imports
from ghorgs_core.config import load_config
from ghorgs_core.server.app import create_app

# Resources
from ghorgs_core.resources import Organization

# Providers
from ghorgs_core.providers import GitHubRESTProvider

# Storage
from ghorgs_core.storage import SQLiteStorage
```

## Extension Points

```
📌 Add Resource:
   src/ghorgs_core/resources/team.py

📌 Add Provider:
   src/ghorgs_core/providers/graphql.py

📌 Add Storage:
   src/ghorgs_core/storage/postgres.py

📌 Add Route:
   src/ghorgs_core/server/routes/teams.py

📌 Add Test:
   tests/test_teams.py
```

---

**Navigation Tip**: Use this file to quickly locate components and understand the project structure.
