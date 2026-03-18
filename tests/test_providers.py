"""
Tests for provider implementations.
"""

from __future__ import annotations

import pytest

from ghorgs_core.resources.org import Organization
from tests.conftest import MockProvider


@pytest.mark.asyncio
async def test_mock_provider_fetch_one(
    mock_provider: MockProvider, sample_org: Organization
) -> None:
    """Test fetching a single org from mock provider."""
    org = await mock_provider.fetch_one("test-org")
    assert org is not None
    assert org.id == "test-org"
    assert org == sample_org


@pytest.mark.asyncio
async def test_mock_provider_fetch_one_not_found(mock_provider: MockProvider) -> None:
    """Test fetching non-existent org returns None."""
    org = await mock_provider.fetch_one("nonexistent")
    assert org is None


@pytest.mark.asyncio
async def test_mock_provider_fetch_many(
    mock_provider: MockProvider, sample_org: Organization
) -> None:
    """Test fetching all orgs from mock provider."""
    orgs = await mock_provider.fetch_many()
    assert len(orgs) == 1
    assert orgs[0] == sample_org


@pytest.mark.asyncio
async def test_mock_provider_validate_connection(mock_provider: MockProvider) -> None:
    """Test connection validation."""
    is_valid = await mock_provider.validate_connection()
    assert is_valid is True


@pytest.mark.asyncio
async def test_provider_context_manager(sample_org: Organization) -> None:
    """Test provider can be used as async context manager."""
    async with MockProvider(orgs=[sample_org]) as provider:
        org = await provider.fetch_one("test-org")
        assert org is not None
