# ghorgs-core Development Guide

## Setup

1. **Install Poetry** (if not already installed):
   ```bash
   curl -sSL https://install.python-poetry.org | python3 -
   ```

2. **Install dependencies**:
   ```bash
   cd packages/ghorgs-core
   poetry install
   ```

3. **Create configuration**:
   ```bash
   cp config/orgs.yaml.example config/orgs.yaml
   # Edit config/orgs.yaml with your GitHub org details
   ```

4. **Set environment variables**:
   ```bash
   export GITHUB_TOKEN_MY_ORG="ghp_yourGitHubTokenHere"
   ```

## Running

### Development Server
   ```bash
   # Using Poetry
   poetry run python -m ghorgs_core
   
   # Or using Make
   make run
   
   # With auto-reload
   make dev
   ```

### Access API
   - API Root: http://localhost:8000/
   - API Docs: http://localhost:8000/docs
   - Health Check: http://localhost:8000/health
   - List Orgs: http://localhost:8000/orgs/

## Testing

```bash
# Run all tests with coverage
make test

# Quick test run (no coverage)
make test-quick

# Run specific test file
poetry run pytest tests/test_resources.py -v

# Run specific test
poetry run pytest tests/test_resources.py::test_organization_creation -v
```

## Code Quality

```bash
# Format code
make format

# Run linters
make lint

# Type checking only
poetry run mypy src
```

## Project Structure

```
ghorgs-core/
├── src/ghorgs_core/           # Source code
│   ├── resources/             # Domain models (Org, Team, etc.)
│   ├── providers/             # Data sources (GitHub API)
│   ├── storage/               # Persistence (SQLite)
│   ├── server/                # FastAPI app
│   │   └── routes/            # API endpoints
│   └── config.py              # Configuration loader
├── tests/                     # Test suite
├── config/                    # Configuration files
└── pyproject.toml             # Project metadata

```

## Development Workflow

1. **Create a feature branch**
2. **Write tests first** (TDD approach)
3. **Implement the feature**
4. **Run tests**: `make test`
5. **Format code**: `make format`
6. **Run linters**: `make lint`
7. **Commit and push**

## Adding New Resources

1. Create `src/ghorgs_core/resources/{resource}.py`
2. Inherit from `Resource` base class
3. Implement required methods: `to_dict()`, `from_dict()`, `validate()`
4. Add provider methods in `providers/github_rest.py`
5. Update storage schema in `storage/sqlite.py`
6. Create API routes in `server/routes/{resource}.py`
7. Write tests in `tests/test_{resource}.py`

## API Examples

### List configured organizations
```bash
curl http://localhost:8000/orgs/
```

### Get organization details
```bash
curl http://localhost:8000/orgs/my-github-org
```

### Refresh organization data
```bash
curl -X POST http://localhost:8000/orgs/my-github-org/refresh
```

## Troubleshooting

### "No module named 'ghorgs_core'"
Run `poetry install` to install the package in development mode.

### "Config file not found"
Create `config/orgs.yaml` from the example file.

### "401 Unauthorized" from GitHub API
Check that your `GITHUB_TOKEN_*` environment variable is set correctly.

### Tests failing
Make sure you've run `poetry install` to install test dependencies.

## Next Steps

See the main project roadmap for upcoming features:
- Team resource implementation
- Repository resource implementation
- GraphQL provider
- Web UI dashboard
- Real-time synchronization
