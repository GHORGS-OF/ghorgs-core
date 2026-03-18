# GHORGS-Core Architecture

## Overview

`ghorgs-core` is the foundational package for the GitHub Organization Resource Graph System (GHORGS). It provides a clean, extensible architecture for managing GitHub organizations, teams, repositories, and related resources.

## Design Principles

### 1. **Separation of Concerns**
Each layer has a single, well-defined responsibility:
- **Resources**: Domain models (what we manage)
- **Providers**: Data sources (where we get data from)
- **Storage**: Persistence (where we store data)
- **Server**: HTTP interface (how users interact)

### 2. **Abstraction Over Implementation**
Base classes define contracts; concrete classes implement them:
```python
Resource (abstract) → Organization (concrete)
Provider (abstract) → GitHubRESTProvider (concrete)
Storage (abstract) → SQLiteStorage (concrete)
```

### 3. **Type Safety**
- All functions have type hints
- Generic types for providers and storage (`Provider[R]`, `Storage[R]`)
- Validated at runtime with Pydantic models
- Checked during development with mypy

### 4. **Async First**
- All I/O operations are async (API calls, database queries)
- Context managers for resource cleanup
- Non-blocking server operations

### 5. **Configuration Over Code**
- YAML-based configuration
- Environment variables for secrets
- No hardcoded values

## Architecture Layers

```
┌─────────────────────────────────────────────────────────┐
│                    FastAPI Server                       │
│                   (HTTP Interface)                      │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│                  API Routes                             │
│         (/orgs, /teams, /repos, etc.)                   │
└────────┬───────────────────────────┬────────────────────┘
         │                           │
┌────────▼────────┐         ┌────────▼────────┐
│   Providers     │         │    Storage      │
│  (Data Source)  │         │  (Persistence)  │
└────────┬────────┘         └────────┬────────┘
         │                           │
         └──────────┬────────────────┘
                    │
           ┌────────▼────────┐
           │   Resources     │
           │ (Domain Models) │
           └─────────────────┘
```

## Component Details

### Resources (Domain Layer)

**Location**: `src/ghorgs_core/resources/`

Domain models representing GitHub entities. Each resource:
- Inherits from `Resource` base class
- Has a unique `resource_type` identifier
- Implements serialization (`to_dict`, `from_dict`)
- Validates its own data

**Example**:
```python
class Organization(Resource):
    resource_type = "organization"
    
    def __init__(self, id: str, name: str, ...):
        super().__init__(id)
        self.name = name
        # ...
    
    def to_dict(self) -> dict[str, Any]:
        # Serialize to dict
        
    @classmethod
    def from_dict(cls, data: dict) -> Organization:
        # Deserialize from dict
        
    def validate(self) -> bool:
        # Validate resource data
```

**Future Resources**:
- Team
- Repository
- User
- Workflow
- Secret
- Invitation

### Providers (Data Source Layer)

**Location**: `src/ghorgs_core/providers/`

Providers fetch data from external sources. Each provider:
- Inherits from `Provider[R]` (generic over resource type)
- Implements async fetch operations
- Handles authentication and rate limiting
- Transforms external data to Resources

**Example**:
```python
class GitHubRESTProvider(Provider[Organization]):
    async def fetch_one(self, id: str) -> Organization | None:
        # Fetch single org from GitHub API
        
    async def fetch_many(self, **filters) -> list[Organization]:
        # Fetch multiple orgs
        
    async def validate_connection(self) -> bool:
        # Test connection
```

**Future Providers**:
- GitHubGraphQLProvider (for complex queries)
- FileSystemProvider (for local snapshots)
- CacheProvider (for read-through caching)

### Storage (Persistence Layer)

**Location**: `src/ghorgs_core/storage/`

Storage backends persist resources. Each storage:
- Inherits from `Storage[R]` (generic over resource type)
- Implements CRUD operations
- Handles transactions and consistency
- Manages schema migrations

**Example**:
```python
class SQLiteStorage(Storage[Organization]):
    async def save(self, resource: Organization) -> None:
        # Save or update
        
    async def get(self, id: str) -> Organization | None:
        # Retrieve by ID
        
    async def delete(self, id: str) -> bool:
        # Delete by ID
        
    async def query(self, **filters) -> list[Organization]:
        # Query with filters
```

**Future Storage**:
- PostgreSQLStorage (for production)
- RedisStorage (for caching)
- InMemoryStorage (for testing)

### Server (HTTP Interface Layer)

**Location**: `src/ghorgs_core/server/`

FastAPI application exposing REST API. Features:
- Auto-generated OpenAPI documentation
- Type-safe request/response models
- Async request handlers
- CORS middleware
- Health checks

**Example Route**:
```python
@router.get("/{org_id}")
async def get_organization(org_id: str, request: Request) -> dict:
    # 1. Get config
    config = request.app.state.config
    
    # 2. Try storage (cache)
    storage = SQLiteStorage(...)
    cached = await storage.get(org_id)
    if cached:
        return cached.to_dict()
    
    # 3. Fetch from provider
    provider = GitHubRESTProvider(...)
    org = await provider.fetch_one(org_id)
    
    # 4. Save to storage
    await storage.save(org)
    
    return org.to_dict()
```

## Data Flow

### Read Operation (GET /orgs/{org_id})
```
1. HTTP Request → FastAPI
         ↓
2. Route Handler → Extract org_id
         ↓
3. Check Storage → SQLite (cache hit?)
         ├─ Yes → Return cached data
         └─ No ↓
4. Fetch Provider → GitHub API
         ↓
5. Save to Storage → Update cache
         ↓
6. Return Response → JSON
```

### Write Operation (POST /orgs/{org_id}/refresh)
```
1. HTTP Request → FastAPI
         ↓
2. Route Handler → Force refresh
         ↓
3. Fetch Provider → GitHub API
         ↓
4. Update Storage → Overwrite cache
         ↓
5. Return Response → Updated data
```

## Extension Points

### Adding a New Resource

1. **Create resource class**: `src/ghorgs_core/resources/team.py`
   ```python
   class Team(Resource):
       resource_type = "team"
       # ... implement methods
   ```

2. **Add provider methods**: `src/ghorgs_core/providers/github_rest.py`
   ```python
   async def fetch_team(self, org_id: str, team_id: str) -> Team:
       # ... fetch team from API
   ```

3. **Create storage table**: `src/ghorgs_core/storage/sqlite.py`
   ```python
   # Add "teams" table in initialize()
   ```

4. **Add API routes**: `src/ghorgs_core/server/routes/teams.py`
   ```python
   @router.get("/orgs/{org_id}/teams/{team_id}")
   async def get_team(...):
       # ... route handler
   ```

5. **Write tests**: `tests/test_teams.py`

### Adding a New Provider

1. **Create provider class**: `src/ghorgs_core/providers/graphql.py`
   ```python
   class GitHubGraphQLProvider(Provider[Organization]):
       async def fetch_one(self, id: str) -> Organization | None:
           # Use GraphQL query instead of REST
   ```

2. **Update config**: Add new provider type to `config.py`

3. **Update routes**: Support provider selection in route handlers

### Adding a New Storage Backend

1. **Create storage class**: `src/ghorgs_core/storage/postgres.py`
   ```python
   class PostgreSQLStorage(Storage[Organization]):
       # Implement using asyncpg
   ```

2. **Update config**: Add new storage type

3. **Add dependencies**: Update `pyproject.toml`

## Testing Strategy

### Unit Tests
- Test each component in isolation
- Mock dependencies (use MockProvider, MockStorage)
- Focus on business logic

### Integration Tests
- Test components working together
- Use in-memory databases (SQLite `:memory:`)
- Test actual API responses

### Test Coverage
- Target: 100% coverage
- All branches tested
- Edge cases covered

## Performance Considerations

### Caching
```
Request → Storage (check cache) → Provider (if miss) → Storage (update)
```

### Rate Limiting
- GitHub API: 5000 requests/hour
- Implement exponential backoff
- Cache aggressively

### Async Operations
- All I/O is async
- Multiple orgs fetched in parallel
- Non-blocking server

## Security

### Token Management
```yaml
# config/orgs.yaml
organizations:
  - name: "my-org"
    token_env: "GITHUB_TOKEN_MY_ORG"  # Prefer env vars
    # NOT: token: "ghp_direct"  # Avoid in config files
```

### API Security
- No authentication in v0.1 (localhost only)
- Future: JWT tokens, API keys
- CORS configured for known origins

## Future Enhancements

### Phase 2: Additional Resources
- Teams
- Repositories
- Users
- Workflows

### Phase 3: Advanced Features
- GraphQL provider
- PostgreSQL storage
- Real-time sync (webhooks)
- Authentication/authorization

### Phase 4: UI
- Web dashboard (React/Vue)
- Real-time updates (WebSockets)
- Interactive org graph visualization

### Phase 5: Production Ready
- Horizontal scaling
- Redis caching
- Monitoring/observability
- CI/CD pipelines

## Development Guidelines

### Code Style
- Black for formatting (100 char line length)
- Ruff for linting
- Type hints on all functions
- Docstrings on all public APIs

### Commit Messages
```
<type>(<scope>): <subject>

<body>

<footer>
```
Types: feat, fix, docs, test, refactor, chore

### Pull Request Process
1. Create feature branch
2. Write tests first (TDD)
3. Implement feature
4. Run `make test && make lint`
5. Update CHANGELOG.md
6. Submit PR with description

## Troubleshooting

### Common Issues

**"ModuleNotFoundError: No module named 'ghorgs_core'"**
- Run `poetry install`

**"Config file not found"**
- Copy `config/orgs.yaml.example` to `config/orgs.yaml`

**"401 Unauthorized" from GitHub**
- Check `GITHUB_TOKEN_*` environment variable
- Verify token has correct scopes (repo, admin:org)

**Tests failing**
- Ensure `poetry install` completed
- Check Python version (requires 3.11+)

## References

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [GitHub API Documentation](https://docs.github.com/en/rest)
- [Poetry Documentation](https://python-poetry.org/docs/)
- [Pydantic Documentation](https://docs.pydantic.dev/)

---

**Version**: 0.1.0  
**Last Updated**: 2026-02-10  
**Maintainer**: GHORGS-OF Team
