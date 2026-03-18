"""
Tests for server and API routes.
"""

from __future__ import annotations

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_root_endpoint(test_client: AsyncClient) -> None:
    """Test the root endpoint returns HTML (UI)."""
    response = await test_client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers.get("content-type", "")
    assert b"<!DOCTYPE html>" in response.content or b"<html" in response.content


@pytest.mark.asyncio
async def test_api_info_endpoint(test_client: AsyncClient) -> None:
    """Test the API info endpoint."""
    response = await test_client.get("/api")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "GHORGS API"
    assert data["version"] == "0.1.0"


@pytest.mark.asyncio
async def test_health_endpoint(test_client: AsyncClient) -> None:
    """Test the health check endpoint."""
    response = await test_client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


@pytest.mark.asyncio
async def test_list_organizations(test_client: AsyncClient) -> None:
    """Test listing configured organizations via API."""
    response = await test_client.get("/api/orgs/")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["id"] == "test-org"
    assert data[0]["provider"] == "github_rest"


@pytest.mark.asyncio
async def test_get_organization_not_configured(test_client: AsyncClient) -> None:
    """Test getting an organization that's not configured via API."""
    response = await test_client.get("/api/orgs/nonexistent-org")
    assert response.status_code == 404
    data = response.json()
    assert "not configured" in data["detail"]
