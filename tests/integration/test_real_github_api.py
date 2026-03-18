"""
Integration tests for GitHub REST API provider.

These tests make REAL API calls to GitHub.
Run only when GITHUB_PAT environment variable is set.

Usage:
    export GITHUB_PAT='your-github-token'
    pytest tests/integration/ -v
"""

from __future__ import annotations

import os

import pytest

from ghorgs_core.providers.github_rest import GitHubRESTProvider


# Skip all tests if no token available
pytestmark = pytest.mark.skipif(
    not os.getenv("GITHUB_PAT"), reason="GITHUB_PAT not set - skipping integration tests"
)


@pytest.fixture
def github_token() -> str:
    """Get GitHub token from environment."""
    token = os.getenv("GITHUB_PAT")
    if not token:
        pytest.skip("GITHUB_PAT environment variable not set")
    return token


@pytest.fixture
async def real_github_provider(github_token: str) -> GitHubRESTProvider:
    """Create a real GitHub provider with user's token."""
    provider = GitHubRESTProvider(token=github_token)
    yield provider
    await provider.cleanup()


@pytest.mark.asyncio
@pytest.mark.integration
async def test_validate_connection_real(real_github_provider: GitHubRESTProvider) -> None:
    """Test connection validation against real GitHub API."""
    is_valid = await real_github_provider.validate_connection()
    assert is_valid is True, "Connection to GitHub API should be valid with proper token"


@pytest.mark.asyncio
@pytest.mark.integration
async def test_fetch_many_real(real_github_provider: GitHubRESTProvider) -> None:
    """Test fetching user's organizations from real GitHub API."""
    orgs = await real_github_provider.fetch_many()

    # User should have at least one org (or this returns empty if user has no orgs)
    # We can't assume user has orgs, so just verify it returns a list
    assert isinstance(orgs, list)

    # If there are orgs, verify they have expected attributes
    if orgs:
        first_org = orgs[0]
        assert first_org.id is not None
        assert first_org.name is not None
        # Verify URL format
        if first_org.url:
            assert first_org.url.startswith("https://github.com/")

        print(f"\n✓ Successfully fetched {len(orgs)} organizations")
        print(f"  First org: {first_org.name} ({first_org.id})")


@pytest.mark.asyncio
@pytest.mark.integration
async def test_fetch_one_real(real_github_provider: GitHubRESTProvider) -> None:
    """Test fetching a specific organization from real GitHub API."""
    # First, get user's orgs to find one we can test with
    orgs = await real_github_provider.fetch_many()

    if not orgs:
        pytest.skip("User has no accessible organizations")

    # Fetch the first org by ID
    org_id = orgs[0].id
    org = await real_github_provider.fetch_one(org_id)

    assert org is not None
    assert org.id == org_id
    assert org.name is not None

    print(f"\n✓ Successfully fetched organization: {org.name}")
    print(f"  Public repos: {org.public_repos}")
    print(f"  Private repos: {org.private_repos}")


@pytest.mark.asyncio
@pytest.mark.integration
async def test_fetch_one_nonexistent(real_github_provider: GitHubRESTProvider) -> None:
    """Test fetching non-existent organization returns None."""
    org = await real_github_provider.fetch_one("this-org-should-not-exist-12345")
    assert org is None


@pytest.mark.asyncio
@pytest.mark.integration
async def test_pagination_real(real_github_provider: GitHubRESTProvider) -> None:
    """Test pagination with real API (if user has many orgs)."""
    # Fetch with small page size to test pagination
    orgs_page1 = await real_github_provider.fetch_many(per_page=5, page=1)

    assert isinstance(orgs_page1, list)
    assert len(orgs_page1) <= 5

    if len(orgs_page1) == 5:
        # User might have more orgs, try page 2
        orgs_page2 = await real_github_provider.fetch_many(per_page=5, page=2)
        assert isinstance(orgs_page2, list)
        print(f"\n✓ Pagination test: Page 1 has {len(orgs_page1)}, Page 2 has {len(orgs_page2)}")


@pytest.mark.asyncio
@pytest.mark.integration
async def test_auto_pagination_real(real_github_provider: GitHubRESTProvider) -> None:
    """Test automatic pagination fetches all accessible orgs."""
    # Don't specify page - should auto-paginate
    all_orgs = await real_github_provider.fetch_many(per_page=10)

    assert isinstance(all_orgs, list)

    if all_orgs:
        print(f"\n✓ Auto-pagination fetched {len(all_orgs)} total organizations")

        # Verify no duplicates
        org_ids = [org.id for org in all_orgs]
        assert len(org_ids) == len(set(org_ids)), "Should not have duplicate organizations"


@pytest.mark.asyncio
@pytest.mark.integration
async def test_context_manager_real(github_token: str) -> None:
    """Test using provider as async context manager with real API."""
    async with GitHubRESTProvider(token=github_token) as provider:
        is_valid = await provider.validate_connection()
        assert is_valid is True

    # Client should be cleaned up after context exit
    assert provider.client is None


@pytest.mark.asyncio
@pytest.mark.integration
async def test_org_has_valid_data(real_github_provider: GitHubRESTProvider) -> None:
    """Test that fetched organizations have valid, complete data."""
    orgs = await real_github_provider.fetch_many()

    if not orgs:
        pytest.skip("User has no accessible organizations")

    for org in orgs:
        # Verify organization passes validation
        assert org.validate(), f"Organization {org.id} failed validation"

        # Check required fields
        assert org.id, "Organization must have an ID"
        assert org.name, "Organization must have a name"

        # Check counts are non-negative
        assert org.public_repos >= 0
        assert org.private_repos >= 0
        assert org.members_count >= 0
        assert org.teams_count >= 0

        print(f"\n✓ {org.name} ({org.id}) - Valid data")
        print(f"  Public: {org.public_repos}, Private: {org.private_repos}")
        print(f"  Members: {org.members_count}, Teams: {org.teams_count}")
