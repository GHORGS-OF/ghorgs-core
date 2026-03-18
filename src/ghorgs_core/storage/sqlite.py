"""
SQLite storage implementation.
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from ghorgs_core.resources.org import Organization
from ghorgs_core.storage.base import Storage


class SQLiteStorage(Storage[Organization]):
    """
    SQLite-based storage for organizations.
    
    Stores organization data in a local SQLite database.
    """

    def __init__(self, db_path: str | Path = "ghorgs.db", **config: Any) -> None:
        """
        Initialize SQLite storage.
        
        Args:
            db_path: Path to SQLite database file
            **config: Additional configuration
        """
        super().__init__(db_path=db_path, **config)
        self.db_path = Path(db_path)
        self.conn: sqlite3.Connection | None = None

    async def initialize(self) -> None:
        """Create database and tables if they don't exist."""
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.row_factory = sqlite3.Row

        # Create organizations table
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS organizations (
                id TEXT PRIMARY KEY,
                data TEXT NOT NULL,
                created_at TEXT,
                updated_at TEXT
            )
            """
        )
        self.conn.commit()

    async def save(self, resource: Organization) -> None:
        """
        Save or update an organization.
        
        Args:
            resource: Organization to save
        """
        if not self.conn:
            await self.initialize()

        assert self.conn is not None  # for type checker

        data_json = json.dumps(resource.to_dict())
        created_at = resource.created_at.isoformat() if resource.created_at else None
        updated_at = resource.updated_at.isoformat() if resource.updated_at else None

        self.conn.execute(
            """
            INSERT OR REPLACE INTO organizations (id, data, created_at, updated_at)
            VALUES (?, ?, ?, ?)
            """,
            (resource.id, data_json, created_at, updated_at),
        )
        self.conn.commit()

    async def get(self, id: str) -> Organization | None:
        """
        Retrieve an organization by ID.
        
        Args:
            id: Organization ID
            
        Returns:
            Organization instance or None
        """
        if not self.conn:
            await self.initialize()

        assert self.conn is not None  # for type checker

        cursor = self.conn.execute(
            "SELECT data FROM organizations WHERE id = ?", (id,)
        )
        row = cursor.fetchone()

        if not row:
            return None

        data = json.loads(row["data"])
        return Organization.from_dict(data)

    async def delete(self, id: str) -> bool:
        """
        Delete an organization by ID.
        
        Args:
            id: Organization ID
            
        Returns:
            True if deleted, False if not found
        """
        if not self.conn:
            await self.initialize()

        assert self.conn is not None  # for type checker

        cursor = self.conn.execute(
            "DELETE FROM organizations WHERE id = ?", (id,)
        )
        self.conn.commit()
        return cursor.rowcount > 0

    async def query(self, **filters: Any) -> list[Organization]:
        """
        Query organizations matching filters.
        
        Args:
            **filters: Filter criteria (not implemented yet)
            
        Returns:
            List of matching organizations
        """
        if not self.conn:
            await self.initialize()

        assert self.conn is not None  # for type checker

        # TODO: Implement filtering logic
        # For now, return all organizations
        cursor = self.conn.execute("SELECT data FROM organizations")
        rows = cursor.fetchall()

        orgs = []
        for row in rows:
            data = json.loads(row["data"])
            orgs.append(Organization.from_dict(data))

        return orgs

    async def cleanup(self) -> None:
        """Close database connection."""
        if self.conn:
            self.conn.close()
            self.conn = None
