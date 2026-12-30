"""
GitHub REST API provider implementation.
"""

from __future__ import annotations

import json
from typing import Any

import httpx

from ghorgs_core.providers.base import Provider
from ghorgs_core.resources.org import Organization
from ghorgs_core.slug import github_slug, is_valid_github_name


class GitHubRESTProvider(Provider[Organization]):
    """
    Provider for GitHub REST API.

    Fetches organization data from GitHub's REST API v3.
    """

    def __init__(
        self,
        token: str | None = None,
        base_url: str = "https://api.github.com",
        **config: Any,
    ) -> None:
        """
        Initialize GitHub REST provider.

        Args:
            token: GitHub personal access token
            base_url: GitHub API base URL
            **config: Additional configuration
        """
        super().__init__(token=token, base_url=base_url, **config)
        self.token = token
        self.base_url = base_url
        self.client: httpx.AsyncClient | None = None
        self.graphql_client: httpx.AsyncClient | None = None

    async def fetch_one(self, id: str) -> Organization | None:
        """
        Fetch a single organization by login.

        Args:
            id: Organization login

        Returns:
            Organization instance or None if not found
        """
        # TODO: Implement actual GitHub API call
        # For now, return None (stub)
        if not self.client:
            self.client = httpx.AsyncClient(
                base_url=self.base_url,
                headers=self._get_headers(),
                timeout=30.0,
            )

        try:
            response = await self.client.get(f"/orgs/{id}")
            if response.status_code == 404:
                return None
            response.raise_for_status()
            data = response.json()
            return self._parse_org(data)
        except httpx.HTTPError:
            # TODO: Add proper error handling and logging
            return None

    async def fetch_many(self, **filters: Any) -> list[Organization]:
        """
        Fetch multiple organizations accessible to authenticated user.

        Args:
            **filters: Optional filters:
                - per_page: Results per page (default: 100, max: 100)
                - page: Page number (default: 1)
                - type: Organization type filter

        Returns:
            List of organizations user has access to
        """
        if not self.client:
            self.client = httpx.AsyncClient(
                base_url=self.base_url,
                headers=self._get_headers(),
                timeout=30.0,
            )

        # GitHub API: user's organizations
        # https://docs.github.com/en/rest/orgs/orgs#list-organizations-for-the-authenticated-user
        orgs: list[Organization] = []

        # Pagination parameters
        per_page = min(filters.get("per_page", 100), 100)
        page = filters.get("page", 1)

        try:
            # For initial implementation, fetch user's orgs
            # Could be extended to support /organizations endpoint for all public orgs
            params: dict[str, Any] = {
                "per_page": per_page,
                "page": page,
            }

            # Support pagination - keep fetching until we get less than per_page
            while True:
                response = await self.client.get("/user/orgs", params=params)
                response.raise_for_status()
                data = response.json()

                if not data:
                    break

                # Parse each org, fetching full details
                for org_summary in data:
                    # Fetch full org details to get all metadata
                    full_org = await self.fetch_one(org_summary["login"])
                    if full_org:
                        orgs.append(full_org)

                # Check if there are more pages
                if len(data) < per_page:
                    break

                # If page filter was explicitly set, don't auto-paginate
                if "page" in filters:
                    break

                params["page"] = params.get("page", 1) + 1

        except httpx.HTTPError as e:
            # Log error and return empty list (or raise depending on error handling policy)
            # For now, return what we have
            print(f"Error fetching organizations: {e}")

        return orgs

    async def validate_connection(self) -> bool:
        """
        Validate connection to GitHub API.

        Returns:
            True if connection successful
        """
        if not self.client:
            self.client = httpx.AsyncClient(
                base_url=self.base_url,
                headers=self._get_headers(),
                timeout=30.0,
            )

        try:
            # Test connection with user endpoint
            response = await self.client.get("/user")
            return response.status_code == 200
        except httpx.HTTPError:
            return False

    async def cleanup(self) -> None:
        """Close HTTP client."""
        if self.client:
            await self.client.aclose()
            self.client = None
        if self.graphql_client:
            await self.graphql_client.aclose()
            self.graphql_client = None

    def _get_graphql_headers(self) -> dict[str, str]:
        """
        Build request headers for GitHub GraphQL API.

        Returns:
            Dictionary of HTTP headers for GitHub GraphQL API requests
        """
        return {
            "Authorization": f"bearer {self.token}",
            "Content-Type": "application/json",
        }

    async def check_name_availability_bulk(self, names: list[str]) -> dict[str, bool]:
        """
        Check availability of multiple GitHub organisation/user names in one GraphQL round-trip.

        Args:
            names: 1–50 candidate names to check.

        Returns:
            Mapping of original input name → True (no owner found) / False (taken).
            Names are normalized with github_slug before lookup. Absence does
            not guarantee that GitHub will allow registration.

        Raises:
            ValueError: For an empty/oversized batch, invalid normalized name, or missing token.
            RuntimeError: For GraphQL errors or an incomplete/malformed result.
            httpx.HTTPStatusError: On non-2xx GraphQL response.
        """
        if not names:
            raise ValueError("names list must not be empty")
        if len(names) > 50:
            raise ValueError("names list must not exceed 50 items")
        if not self.token:
            raise ValueError("GitHub token required for GraphQL API")

        # Keep original result keys, but query validated normalized slugs.
        pairs: list[tuple[str, str]] = []
        for name in names:
            sanitized = github_slug(name)
            if not is_valid_github_name(sanitized):
                raise ValueError("Each name must normalize to a valid 1-39 character GitHub slug")
            pairs.append((name, sanitized))

        # Build aliased GraphQL query.
        fields = "\n    ".join(
            f'n{i}: repositoryOwner(login: "{sanitized}") {{ login }}'
            for i, (_, sanitized) in enumerate(pairs)
        )
        query = f"query {{\n    {fields}\n}}"

        if not self.graphql_client:
            self.graphql_client = httpx.AsyncClient(timeout=30.0)

        response = await self.graphql_client.post(
            "https://api.github.com/graphql",
            headers=self._get_graphql_headers(),
            content=json.dumps({"query": query}).encode(),
        )
        response.raise_for_status()
        payload = response.json()
        if not isinstance(payload, dict) or payload.get("errors"):
            raise RuntimeError("GitHub GraphQL query failed; name availability is unknown")
        data = payload.get("data")
        if not isinstance(data, dict):
            raise RuntimeError("GitHub GraphQL returned no result data; availability is unknown")

        result: dict[str, bool] = {}
        for i, (original, _) in enumerate(pairs):
            alias = f"n{i}"
            if alias not in data:
                raise RuntimeError("GitHub GraphQL returned an incomplete result")
            owner = data[alias]
            if owner is not None and (
                not isinstance(owner, dict)
                or not isinstance(owner.get("login"), str)
                or not owner["login"]
            ):
                raise RuntimeError("GitHub GraphQL returned an invalid owner result")
            result[original] = owner is None
        return result

    def _get_headers(self) -> dict[str, str]:
        """
        Build request headers with authentication.

        Returns:
            Dictionary of HTTP headers for GitHub API requests
        """
        headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "GHORGS-AWG26-0.1.Q",
        }
        if self.token:
            # GitHub supports both "token" and "Bearer" for personal access tokens
            # Using "Bearer" as it's the more modern OAuth2 standard
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def _parse_org(self, data: dict[str, Any]) -> Organization:
        """
        Parse GitHub API response into Organization resource.

        Args:
            data: Raw API response data

        Returns:
            Organization instance
        """
        return Organization(
            id=data["login"],
            name=data.get("name"),
            description=data.get("description"),
            public_repos=data.get("public_repos", 0),
            private_repos=data.get("total_private_repos", 0),
            members_count=data.get("members_count", 0),
            teams_count=data.get("teams_count", 0),
            url=data.get("html_url"),
            avatar_url=data.get("avatar_url"),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at"),
        )
