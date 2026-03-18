"""
Organization API routes.
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException, Request

from ghorgs_core.config import get_token_for_org
from ghorgs_core.providers.github_rest import GitHubRESTProvider
from ghorgs_core.resources.org import Organization
from ghorgs_core.storage.sqlite import SQLiteStorage

router = APIRouter()


@router.get("/")
async def list_organizations(request: Request) -> list[dict[str, Any]]:
    """
    List all configured organizations.
    
    Returns:
        List of organization summaries
    """
    config = request.app.state.config

    # Return configured orgs as basic info
    orgs = []
    for org_config in config.organizations:
        orgs.append(
            {
                "id": org_config.name,
                "name": org_config.name,
                "provider": org_config.provider,
                "storage": org_config.storage,
            }
        )

    return orgs


@router.get("/{org_id}")
async def get_organization(org_id: str, request: Request) -> dict[str, Any]:
    """
    Get details for a specific organization.
    
    Args:
        org_id: Organization identifier
        
    Returns:
        Organization details
        
    Raises:
        HTTPException: If organization not found
    """
    config = request.app.state.config

    # Find org config
    org_config = None
    for oc in config.organizations:
        if oc.name == org_id:
            org_config = oc
            break

    if not org_config:
        raise HTTPException(status_code=404, detail=f"Organization '{org_id}' not configured")

    # Try to load from storage first
    storage = SQLiteStorage(
        db_path=org_config.storage_path or f"data/{org_id}.db"
    )
    async with storage:
        cached_org = await storage.get(org_id)
        if cached_org:
            return cached_org.to_dict()

    # If not in storage, fetch from provider
    token = get_token_for_org(org_config)
    provider = GitHubRESTProvider(token=token, base_url=org_config.url)

    async with provider:
        org = await provider.fetch_one(org_id)
        if not org:
            raise HTTPException(
                status_code=404, detail=f"Organization '{org_id}' not found in provider"
            )

        # Save to storage for future requests
        async with storage:
            await storage.save(org)

        return org.to_dict()


@router.post("/{org_id}/refresh")
async def refresh_organization(org_id: str, request: Request) -> dict[str, Any]:
    """
    Refresh organization data from provider.
    
    Args:
        org_id: Organization identifier
        
    Returns:
        Updated organization details
        
    Raises:
        HTTPException: If organization not found
    """
    config = request.app.state.config

    # Find org config
    org_config = None
    for oc in config.organizations:
        if oc.name == org_id:
            org_config = oc
            break

    if not org_config:
        raise HTTPException(status_code=404, detail=f"Organization '{org_id}' not configured")

    # Fetch from provider
    token = get_token_for_org(org_config)
    provider = GitHubRESTProvider(token=token, base_url=org_config.url)

    async with provider:
        org = await provider.fetch_one(org_id)
        if not org:
            raise HTTPException(
                status_code=404, detail=f"Organization '{org_id}' not found in provider"
            )

        # Update storage
        storage = SQLiteStorage(
            db_path=org_config.storage_path or f"data/{org_id}.db"
        )
        async with storage:
            await storage.save(org)

        return org.to_dict()
