"""
Tests for storage implementations.
"""

from __future__ import annotations

import pytest

from ghorgs_core.resources.org import Organization
from ghorgs_core.storage.sqlite import SQLiteStorage


@pytest.mark.asyncio
async def test_sqlite_storage_save_and_get(sample_org: Organization) -> None:
    """Test saving and retrieving an org from SQLite storage."""
    storage = SQLiteStorage(db_path=":memory:")

    async with storage:
        # Save org
        await storage.save(sample_org)

        # Retrieve it
        retrieved = await storage.get("test-org")
        assert retrieved is not None
        assert retrieved.id == sample_org.id
        assert retrieved.name == sample_org.name
        assert retrieved.public_repos == sample_org.public_repos


@pytest.mark.asyncio
async def test_sqlite_storage_get_not_found() -> None:
    """Test retrieving non-existent org returns None."""
    storage = SQLiteStorage(db_path=":memory:")

    async with storage:
        org = await storage.get("nonexistent")
        assert org is None


@pytest.mark.asyncio
async def test_sqlite_storage_delete(sample_org: Organization) -> None:
    """Test deleting an org from storage."""
    storage = SQLiteStorage(db_path=":memory:")

    async with storage:
        # Save org
        await storage.save(sample_org)

        # Delete it
        deleted = await storage.delete("test-org")
        assert deleted is True

        # Verify it's gone
        org = await storage.get("test-org")
        assert org is None


@pytest.mark.asyncio
async def test_sqlite_storage_delete_not_found() -> None:
    """Test deleting non-existent org returns False."""
    storage = SQLiteStorage(db_path=":memory:")

    async with storage:
        deleted = await storage.delete("nonexistent")
        assert deleted is False


@pytest.mark.asyncio
async def test_sqlite_storage_query(sample_org: Organization) -> None:
    """Test querying orgs from storage."""
    storage = SQLiteStorage(db_path=":memory:")

    async with storage:
        # Save multiple orgs
        await storage.save(sample_org)
        org2 = Organization(id="org2", name="Org 2")
        await storage.save(org2)

        # Query all
        orgs = await storage.query()
        assert len(orgs) == 2
        assert any(org.id == "test-org" for org in orgs)
        assert any(org.id == "org2" for org in orgs)


@pytest.mark.asyncio
async def test_sqlite_storage_update(sample_org: Organization) -> None:
    """Test updating an existing org."""
    storage = SQLiteStorage(db_path=":memory:")

    async with storage:
        # Save initial org
        await storage.save(sample_org)

        # Update it
        sample_org.public_repos = 99
        await storage.save(sample_org)

        # Retrieve and verify
        retrieved = await storage.get("test-org")
        assert retrieved is not None
        assert retrieved.public_repos == 99


@pytest.mark.asyncio
async def test_storage_context_manager(sample_org: Organization) -> None:
    """Test storage can be used as async context manager."""
    async with SQLiteStorage(db_path=":memory:") as storage:
        await storage.save(sample_org)
        org = await storage.get("test-org")
        assert org is not None
