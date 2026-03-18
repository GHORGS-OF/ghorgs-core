"""
Base Provider abstraction for data sources.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Generic, TypeVar

from ghorgs_core.resources.base import Resource

# Type variable for Resource subclasses
R = TypeVar("R", bound=Resource)


class Provider(ABC, Generic[R]):
    """
    Abstract base class for data providers.
    
    Providers fetch data from external sources (GitHub API, local files, etc.)
    and convert it into Resource instances.
    
    Each provider handles:
    - Authentication/authorization
    - API calls or file system access
    - Rate limiting and error handling
    - Data transformation to Resource format
    """

    def __init__(self, **config: Any) -> None:
        """
        Initialize provider with configuration.
        
        Args:
            **config: Provider-specific configuration (tokens, URLs, etc.)
        """
        self.config = config

    @abstractmethod
    async def fetch_one(self, id: str) -> R | None:
        """
        Fetch a single resource by ID.
        
        Args:
            id: Resource identifier
            
        Returns:
            Resource instance or None if not found
        """
        pass

    @abstractmethod
    async def fetch_many(self, **filters: Any) -> list[R]:
        """
        Fetch multiple resources matching filters.
        
        Args:
            **filters: Provider-specific filter criteria
            
        Returns:
            List of matching resources
        """
        pass

    @abstractmethod
    async def validate_connection(self) -> bool:
        """
        Validate provider can connect to data source.
        
        Returns:
            True if connection successful, False otherwise
        """
        pass

    async def __aenter__(self) -> Provider[R]:
        """Async context manager entry."""
        return self

    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Async context manager exit."""
        await self.cleanup()

    async def cleanup(self) -> None:
        """
        Cleanup resources (connections, file handles, etc.).
        
        Override in subclasses if needed.
        """
        pass
