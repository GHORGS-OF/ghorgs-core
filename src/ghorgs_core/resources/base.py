"""
Base Resource abstraction for GitHub entities.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, ClassVar


class Resource(ABC):
    """
    Abstract base class for all GitHub resources.
    
    Resources represent domain entities like Organizations, Teams, Repositories, etc.
    Each resource has:
    - A unique identifier
    - Metadata (created_at, updated_at, etc.)
    - Resource-specific attributes
    - Methods for serialization
    """

    # Class-level identifier for resource type (e.g., "organization", "team")
    resource_type: ClassVar[str]

    def __init__(self, id: str, **kwargs: Any) -> None:
        """
        Initialize a resource.
        
        Args:
            id: Unique identifier for this resource
            **kwargs: Resource-specific attributes
        """
        self.id = id
        self.created_at: datetime | None = kwargs.get("created_at")
        self.updated_at: datetime | None = kwargs.get("updated_at")
        self._metadata: dict[str, Any] = kwargs

    @abstractmethod
    def to_dict(self) -> dict[str, Any]:
        """
        Serialize resource to dictionary.
        
        Returns:
            Dictionary representation of resource
        """
        pass

    @classmethod
    @abstractmethod
    def from_dict(cls, data: dict[str, Any]) -> Resource:
        """
        Deserialize resource from dictionary.
        
        Args:
            data: Dictionary containing resource data
            
        Returns:
            Resource instance
        """
        pass

    @abstractmethod
    def validate(self) -> bool:
        """
        Validate resource data.
        
        Returns:
            True if resource is valid, False otherwise
        """
        pass

    def __repr__(self) -> str:
        """String representation of resource."""
        return f"<{self.__class__.__name__} id={self.id}>"

    def __eq__(self, other: object) -> bool:
        """Equality comparison based on ID and type."""
        if not isinstance(other, Resource):
            return NotImplemented
        return self.id == other.id and type(self) == type(other)

    def __hash__(self) -> int:
        """Hash based on ID and type."""
        return hash((self.id, type(self)))
