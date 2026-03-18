"""
Base Storage abstraction for persistence.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Generic, TypeVar

from ghorgs_core.resources.base import Resource

# Type variable for Resource subclasses
R = TypeVar("R", bound=Resource)


class Storage(ABC, Generic[R]):
    """
    Abstract base class for storage backends.
    
    Storage backends persist resources to disk, database, or memory.
    
    Each storage implementation handles:
    - CRUD operations (Create, Read, Update, Delete)
    - Querying and filtering
    - Transactions and consistency
    - Schema migrations
    """

    def __init__(self, **config: Any) -> None:
        """
        Initialize storage with configuration.
        
        Args:
            **config: Storage-specific configuration (paths, connection strings, etc.)
        """
        self.config = config

    @abstractmethod
    async def save(self, resource: R) -> None:
        """
        Save or update a resource.
        
        Args:
            resource: Resource to save
        """
        pass

    @abstractmethod
    async def get(self, id: str) -> R | None:
        """
        Retrieve a resource by ID.
        
        Args:
            id: Resource identifier
            
        Returns:
            Resource instance or None if not found
        """
        pass

    @abstractmethod
    async def delete(self, id: str) -> bool:
        """
        Delete a resource by ID.
        
        Args:
            id: Resource identifier
            
        Returns:
            True if deleted, False if not found
        """
        pass

    @abstractmethod
    async def query(self, **filters: Any) -> list[R]:
        """
        Query resources matching filters.
        
        Args:
            **filters: Storage-specific filter criteria
            
        Returns:
            List of matching resources
        """
        pass

    @abstractmethod
    async def initialize(self) -> None:
        """
        Initialize storage (create tables, directories, etc.).
        """
        pass

    async def __aenter__(self) -> Storage[R]:
        """Async context manager entry."""
        await self.initialize()
        return self

    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Async context manager exit."""
        await self.cleanup()

    async def cleanup(self) -> None:
        """
        Cleanup resources (close connections, flush buffers, etc.).
        
        Override in subclasses if needed.
        """
        pass
