"""
Tests for GitHub REST API provider.
"""

from __future__ import annotations

from unittest.mock import AsyncMock, Mock, patch

import httpx
import pytest

from ghorgs_core.providers.github_rest import GitHubRESTProvider
from ghorgs_core.resources.org import Organization


@pytest.fixture
def github_api_org_data() -> dict:
    """Sample GitHub API organization response."""
    return {
        "login": "test-org",
        "id": 12345,
        "name": "Test Organization",
        "description": "A test organization",
        "html_url": "https://github.com/test-org",
        "avatar_url": "https://github.com/test-org.png",
        "public_repos": 10,
        "total_private_repos": 5,
        "members_count": 25,
        "teams_count": 3,
        "created_at": "2020-01-01T00:00:00Z",
        "updated_at": "2024-01-01T00:00:00Z",
    }


@pytest.fixture
def github_provider() -> GitHubRESTProvider:
    """Create a GitHub REST provider with test token."""
    return GitHubRESTProvider(token="test-token")


@pytest.mark.asyncio
async def test_fetch_one_success(
    github_provider: GitHubRESTProvider, github_api_org_data: dict
) -> None:
    """Test fetching a single organization successfully."""

    async def mock_get(*args, **kwargs):
        mock_response = Mock()
        mock_response.json = Mock(return_value=github_api_org_data)
        mock_response.status_code = 200
        mock_response.raise_for_status = Mock()
        return mock_response

    with patch.object(httpx.AsyncClient, "get", side_effect=mock_get):
        org = await github_provider.fetch_one("test-org")

    assert org is not None
    assert org.id == "test-org"
    assert org.name == "Test Organization"
    assert org.description == "A test organization"
    assert org.public_repos == 10
    assert org.private_repos == 5
    assert org.members_count == 25
    assert org.teams_count == 3


@pytest.mark.asyncio
async def test_fetch_one_not_found(github_provider: GitHubRESTProvider) -> None:
    """Test fetching non-existent organization returns None."""
    mock_response = Mock()
    mock_response.status_code = 404

    with patch.object(httpx.AsyncClient, "get", return_value=mock_response):
        org = await github_provider.fetch_one("nonexistent")

    assert org is None


@pytest.mark.asyncio
async def test_fetch_one_http_error(github_provider: GitHubRESTProvider) -> None:
    """Test handling HTTP errors when fetching organization."""

    async def mock_get(*args, **kwargs):
        mock_response = Mock()
        mock_response.raise_for_status.side_effect = httpx.HTTPStatusError(
            "Error", request=AsyncMock(), response=mock_response
        )
        return mock_response

    with patch.object(httpx.AsyncClient, "get", side_effect=mock_get):
        org = await github_provider.fetch_one("error-org")

    assert org is None


@pytest.mark.asyncio
async def test_fetch_many_single_page(
    github_provider: GitHubRESTProvider, github_api_org_data: dict
) -> None:
    """Test fetching organizations with single page of results."""

    async def mock_get(url: str, **kwargs):
        mock_response = Mock()
        if "/user/orgs" in url:
            mock_response.json = Mock(return_value=[{"login": "test-org"}])
        else:
            mock_response.json = Mock(return_value=github_api_org_data)
        mock_response.status_code = 200
        mock_response.raise_for_status = Mock()
        return mock_response

    with patch.object(httpx.AsyncClient, "get", side_effect=mock_get):
        orgs = await github_provider.fetch_many()

    assert len(orgs) == 1
    assert orgs[0].id == "test-org"
    assert orgs[0].name == "Test Organization"


@pytest.mark.asyncio
async def test_fetch_many_multiple_pages(
    github_provider: GitHubRESTProvider, github_api_org_data: dict
) -> None:
    """Test fetching organizations with pagination."""

    call_count = 0

    async def mock_get(url: str, **kwargs):
        nonlocal call_count
        mock_response = Mock()

        if "/user/orgs" in url:
            call_count += 1
            if call_count == 1:
                # First page: 100 orgs
                mock_response.json = Mock(return_value=[{"login": f"org-{i}"} for i in range(100)])
            else:
                # Second page: 25 orgs (partial page means end)
                mock_response.json = Mock(
                    return_value=[{"login": f"org-{i}"} for i in range(100, 125)]
                )
        else:
            # Mock org details
            mock_response.json = Mock(return_value=github_api_org_data)

        mock_response.status_code = 200
        mock_response.raise_for_status = Mock()
        return mock_response

    with patch.object(httpx.AsyncClient, "get", side_effect=mock_get):
        orgs = await github_provider.fetch_many()

    assert len(orgs) == 125


@pytest.mark.asyncio
async def test_fetch_many_empty_result(github_provider: GitHubRESTProvider) -> None:
    """Test fetching organizations with no results."""

    async def mock_get(*args, **kwargs):
        mock_response = Mock()
        mock_response.json = Mock(return_value=[])
        mock_response.status_code = 200
        mock_response.raise_for_status = Mock()
        return mock_response

    with patch.object(httpx.AsyncClient, "get", side_effect=mock_get):
        orgs = await github_provider.fetch_many()

    assert len(orgs) == 0


@pytest.mark.asyncio
async def test_fetch_many_with_page_param(
    github_provider: GitHubRESTProvider, github_api_org_data: dict
) -> None:
    """Test fetching specific page doesn't auto-paginate."""

    async def mock_get(url: str, **kwargs):
        mock_response = Mock()
        if "/user/orgs" in url:
            # Full page of results
            mock_response.json = Mock(return_value=[{"login": f"org-{i}"} for i in range(100)])
        else:
            mock_response.json = Mock(return_value=github_api_org_data)

        mock_response.status_code = 200
        mock_response.raise_for_status = Mock()
        return mock_response

    with patch.object(httpx.AsyncClient, "get", side_effect=mock_get):
        orgs = await github_provider.fetch_many(page=2)

    # Should only fetch page 2, not auto-paginate
    assert len(orgs) == 100


@pytest.mark.asyncio
async def test_validate_connection_success(github_provider: GitHubRESTProvider) -> None:
    """Test successful connection validation."""
    mock_response = Mock()
    mock_response.status_code = 200

    with patch.object(httpx.AsyncClient, "get", return_value=mock_response):
        is_valid = await github_provider.validate_connection()

    assert is_valid is True


@pytest.mark.asyncio
async def test_validate_connection_failure(github_provider: GitHubRESTProvider) -> None:
    """Test failed connection validation."""
    with patch.object(
        httpx.AsyncClient, "get", side_effect=httpx.ConnectError("Connection failed")
    ):
        is_valid = await github_provider.validate_connection()

    assert is_valid is False


@pytest.mark.asyncio
async def test_cleanup_closes_client(github_provider: GitHubRESTProvider) -> None:
    """Test cleanup properly closes HTTP client."""
    # Initialize client by making a request
    mock_response = Mock()
    mock_response.status_code = 200

    with patch.object(httpx.AsyncClient, "get", return_value=mock_response):
        await github_provider.validate_connection()

    assert github_provider.client is not None

    # Cleanup should close client
    await github_provider.cleanup()
    assert github_provider.client is None


@pytest.mark.asyncio
async def test_context_manager(github_api_org_data: dict) -> None:
    """Test provider works as async context manager."""

    async def mock_get(*args, **kwargs):
        mock_response = Mock()
        mock_response.json = Mock(return_value=github_api_org_data)
        mock_response.status_code = 200
        mock_response.raise_for_status = Mock()
        return mock_response

    async with GitHubRESTProvider(token="test-token") as provider:
        with patch.object(httpx.AsyncClient, "get", side_effect=mock_get):
            org = await provider.fetch_one("test-org")
        assert org is not None


def test_get_headers_with_token() -> None:
    """Test headers include Bearer token when provided."""
    provider = GitHubRESTProvider(token="test-token")
    headers = provider._get_headers()

    assert headers["Authorization"] == "Bearer test-token"
    assert headers["Accept"] == "application/vnd.github.v3+json"
    assert headers["User-Agent"] == "GHORGS-AWG26-0.1.Q"


def test_get_headers_without_token() -> None:
    """Test headers work without token."""
    provider = GitHubRESTProvider()
    headers = provider._get_headers()

    assert "Authorization" not in headers
    assert headers["Accept"] == "application/vnd.github.v3+json"


def test_parse_org(github_provider: GitHubRESTProvider, github_api_org_data: dict) -> None:
    """Test parsing GitHub API response into Organization."""
    org = github_provider._parse_org(github_api_org_data)

    assert isinstance(org, Organization)
    assert org.id == "test-org"
    assert org.name == "Test Organization"
    assert org.description == "A test organization"
    assert org.public_repos == 10
    assert org.private_repos == 5
    assert org.members_count == 25
    assert org.teams_count == 3
    assert org.url == "https://github.com/test-org"
    assert org.avatar_url == "https://github.com/test-org.png"


# ---------------------------------------------------------------------------
# check_name_availability_bulk tests
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_check_name_availability_bulk_mixed(
    github_provider: GitHubRESTProvider,
) -> None:
    """Mixed batch: one available (null), two taken (non-null)."""
    graphql_response = {
        "data": {
            "n0": None,  # apple → available
            "n1": {"login": "vanity99"},  # vanity99 → taken
            "n2": {"login": "microsoft"},  # microsoft → taken
        }
    }

    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.raise_for_status = Mock()
    mock_response.json = Mock(return_value=graphql_response)

    with patch.object(
        httpx.AsyncClient, "post", new_callable=AsyncMock, return_value=mock_response
    ):
        result = await github_provider.check_name_availability_bulk(
            ["apple", "vanity99", "microsoft"]
        )

    assert result == {"apple": True, "vanity99": False, "microsoft": False}


@pytest.mark.asyncio
async def test_check_name_availability_bulk_all_available(
    github_provider: GitHubRESTProvider,
) -> None:
    """All names return null → all available."""
    graphql_response = {
        "data": {
            "n0": None,
            "n1": None,
        }
    }

    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.raise_for_status = Mock()
    mock_response.json = Mock(return_value=graphql_response)

    with patch.object(
        httpx.AsyncClient, "post", new_callable=AsyncMock, return_value=mock_response
    ):
        result = await github_provider.check_name_availability_bulk(["free-name-a", "free-name-b"])

    assert result == {"free-name-a": True, "free-name-b": True}


@pytest.mark.asyncio
async def test_check_name_availability_bulk_too_many() -> None:
    """Passing 51 names raises ValueError."""
    provider = GitHubRESTProvider(token="test-token")
    with pytest.raises(ValueError, match="50"):
        await provider.check_name_availability_bulk([f"name-{i}" for i in range(51)])


@pytest.mark.asyncio
async def test_check_name_availability_bulk_empty() -> None:
    """Passing empty list raises ValueError."""
    provider = GitHubRESTProvider(token="test-token")
    with pytest.raises(ValueError):
        await provider.check_name_availability_bulk([])


@pytest.mark.asyncio
async def test_check_name_availability_bulk_no_token() -> None:
    """`GitHubRESTProvider(token=None)` raises ValueError before any network call."""
    provider = GitHubRESTProvider(token=None)
    with pytest.raises(ValueError, match="token"):
        await provider.check_name_availability_bulk(["some-name"])


@pytest.mark.asyncio
async def test_bulk_normalizes_names_and_preserves_keys(
    github_provider: GitHubRESTProvider,
) -> None:
    response = httpx.Response(
        200,
        json={"data": {"n0": {"login": "train-of"}}},
        request=httpx.Request("POST", "https://api.github.com/graphql"),
    )
    with patch.object(
        httpx.AsyncClient, "post", new_callable=AsyncMock, return_value=response
    ) as post:
        result = await github_provider.check_name_availability_bulk(["🚄TRAIN🚄OF🚄"])
    import json

    query = json.loads(post.call_args.kwargs["content"])["query"]
    assert 'login: "train-of"' in query
    assert "🚄" not in query
    assert result == {"🚄TRAIN🚄OF🚄": False}
    await github_provider.cleanup()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "payload",
    [
        {"errors": [{"message": "query failed"}]},
        {"data": {"n0": None}, "errors": [{"message": "field failed", "path": ["n0"]}]},
        {"data": {"n0": None}, "errors": [{"message": "permission denied"}]},
        {"data": None},
        {"data": {}},
        {"data": {"n0": False}},
        {"data": {"n0": {}}},
        {"data": {"n0": {"login": ""}}},
        [],
    ],
)
async def test_bulk_rejects_unknown_results(
    github_provider: GitHubRESTProvider, payload: object
) -> None:
    response = httpx.Response(
        200, json=payload, request=httpx.Request("POST", "https://api.github.com/graphql")
    )
    with patch.object(httpx.AsyncClient, "post", new_callable=AsyncMock, return_value=response):
        with pytest.raises(RuntimeError):
            await github_provider.check_name_availability_bulk(["test-name"])
    await github_provider.cleanup()


@pytest.mark.asyncio
@pytest.mark.parametrize("name", ["", "   ", "🚄", "---", "a" * 40])
async def test_bulk_rejects_invalid_normalized_names_before_request(name: str) -> None:
    async with GitHubRESTProvider(token="test-token") as provider:
        with patch.object(httpx.AsyncClient, "post", new_callable=AsyncMock) as post:
            with pytest.raises(ValueError, match="slug"):
                await provider.check_name_availability_bulk([name])
        post.assert_not_called()


@pytest.mark.asyncio
async def test_bulk_handles_slug_collisions(github_provider: GitHubRESTProvider) -> None:
    response = httpx.Response(
        200,
        json={"data": {"n0": {"login": "train-of"}, "n1": {"login": "train-of"}}},
        request=httpx.Request("POST", "https://api.github.com/graphql"),
    )
    with patch.object(httpx.AsyncClient, "post", new_callable=AsyncMock, return_value=response):
        result = await github_provider.check_name_availability_bulk(["TRAIN-OF", "🚄train🚄of🚄"])
    assert result == {"TRAIN-OF": False, "🚄train🚄of🚄": False}
    await github_provider.cleanup()
