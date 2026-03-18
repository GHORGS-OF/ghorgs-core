"""
Pytest configuration and fixtures.
"""

from __future__ import annotations

from typing import AsyncIterator

import pytest
from httpx import AsyncClient

from ghorgs_core.config import GhorgsConfig, OrgConfig
from ghorgs_core.providers.base import Provider
from ghorgs_core.resources.org import Organization
from ghorgs_core.server.app import create_app


@pytest.fixture
def sample_org() -> Organization:
    """Create a sample organization for testing."""
    return Organization(
        id="test-org",
        name="Test Organization",
        description="A test organization",
        public_repos=10,
        private_repos=5,
        members_count=25,
        teams_count=3,
        url="https://github.com/test-org",
        avatar_url="https://github.com/test-org.png",
    )


@pytest.fixture
def sample_org_config() -> OrgConfig:
    """Create a sample org configuration."""
    return OrgConfig(
        name="test-org",
        provider="github_rest",
        token="test-token",
        storage="sqlite",
        storage_path=":memory:",
    )


@pytest.fixture
def sample_config(sample_org_config: OrgConfig) -> GhorgsConfig:
    """Create a sample ghorgs configuration."""
    return GhorgsConfig(
        organizations=[sample_org_config],
        server_host="127.0.0.1",
        server_port=8000,
        debug=True,
    )


class MockProvider(Provider[Organization]):
    """Mock provider for testing."""

    def __init__(self, orgs: list[Organization] | None = None, **config: object) -> None:
        super().__init__(**config)
        self.orgs = orgs or []

    async def fetch_one(self, id: str) -> Organization | None:
        """Fetch org by ID."""
        for org in self.orgs:
            if org.id == id:
                return org
        return None

    async def fetch_many(self, **filters: object) -> list[Organization]:
        """Fetch all orgs."""
        return self.orgs

    async def validate_connection(self) -> bool:
        """Always valid for mock."""
        return True


@pytest.fixture
def mock_provider(sample_org: Organization) -> MockProvider:
    """Create a mock provider with sample data."""
    return MockProvider(orgs=[sample_org])


@pytest.fixture
async def test_client(sample_config: GhorgsConfig) -> AsyncIterator[AsyncClient]:
    """Create a test client for the FastAPI app."""
    app = create_app()
    app.state.config = sample_config

    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client
