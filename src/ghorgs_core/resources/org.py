"""
Organization resource implementation.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, ClassVar

from ghorgs_core.resources.base import Resource


class Organization(Resource):
    """
    Represents a GitHub organization.
    
    Attributes:
        id: Organization ID (GitHub org login)
        name: Display name
        description: Organization description
        created_at: When org was created
        updated_at: When org was last updated
        public_repos: Number of public repositories
        private_repos: Number of private repositories
        members_count: Number of members
        teams_count: Number of teams
        url: Organization URL
        avatar_url: Organization avatar URL
    """

    resource_type: ClassVar[str] = "organization"

    def __init__(
        self,
        id: str,
        name: str | None = None,
        description: str | None = None,
        public_repos: int = 0,
        private_repos: int = 0,
        members_count: int = 0,
        teams_count: int = 0,
        url: str | None = None,
        avatar_url: str | None = None,
        **kwargs: Any,
    ) -> None:
        """
        Initialize an Organization resource.
        
        Args:
            id: Organization login/identifier
            name: Display name
            description: Organization description
            public_repos: Number of public repositories
            private_repos: Number of private repositories
            members_count: Number of members
            teams_count: Number of teams
            url: Organization URL
            avatar_url: Avatar URL
            **kwargs: Additional metadata
        """
        super().__init__(id, **kwargs)
        self.name = name or id
        self.description = description
        self.public_repos = public_repos
        self.private_repos = private_repos
        self.members_count = members_count
        self.teams_count = teams_count
        self.url = url
        self.avatar_url = avatar_url

    def to_dict(self) -> dict[str, Any]:
        """Serialize organization to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "public_repos": self.public_repos,
            "private_repos": self.private_repos,
            "members_count": self.members_count,
            "teams_count": self.teams_count,
            "url": self.url,
            "avatar_url": self.avatar_url,
            "resource_type": self.resource_type,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Organization:
        """Deserialize organization from dictionary."""
        # Parse datetime fields if present
        if "created_at" in data and isinstance(data["created_at"], str):
            data["created_at"] = datetime.fromisoformat(data["created_at"])
        if "updated_at" in data and isinstance(data["updated_at"], str):
            data["updated_at"] = datetime.fromisoformat(data["updated_at"])

        return cls(**data)

    def validate(self) -> bool:
        """Validate organization data."""
        # Organization must have an ID (login)
        if not self.id:
            return False
        # Counts should be non-negative
        if self.public_repos < 0 or self.private_repos < 0:
            return False
        if self.members_count < 0 or self.teams_count < 0:
            return False
        return True

    def __repr__(self) -> str:
        """String representation of organization."""
        return f"<Organization id={self.id} name={self.name}>"
