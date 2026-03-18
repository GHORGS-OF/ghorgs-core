# Changelog

All notable changes to ghorgs-core will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-02-10

### Added
- Initial project structure and foundation
- Base abstractions for Resources, Providers, and Storage
- Organization resource implementation
- GitHub REST API provider (basic implementation)
- SQLite storage backend
- FastAPI server with organization endpoints
- Configuration management via YAML
- Comprehensive test suite
- Development tooling (Makefile, formatting, linting)
- Documentation (README, DEVELOPMENT guide)

### Features
- `/orgs/` - List configured organizations
- `/orgs/{org_id}` - Get organization details
- `/orgs/{org_id}/refresh` - Refresh org data from GitHub
- Health check endpoint
- Interactive API documentation (Swagger/ReDoc)

### Architecture
- Clean separation of concerns (resources, providers, storage, server)
- Type-safe with comprehensive type hints
- Async/await throughout
- Context managers for resource cleanup
- Extensible provider and storage abstractions

### Testing
- 100% test coverage target
- Unit tests for all components
- Integration tests for API endpoints
- Mock providers for testing
- Pytest with async support

### Development
- Poetry for dependency management
- Black for code formatting
- Ruff for linting
- Mypy for type checking
- Pre-configured development environment

[0.1.0]: https://github.com/DarienSirius/ghorgs-of/releases/tag/v0.1.0
