"""
Tests for resource implementations.
"""

from __future__ import annotations

from datetime import datetime

import pytest

from ghorgs_core.resources.org import Organization


def test_organization_creation(sample_org: Organization) -> None:
    """Test creating an organization."""
    assert sample_org.id == "test-org"
    assert sample_org.name == "Test Organization"
    assert sample_org.resource_type == "organization"


def test_organization_to_dict(sample_org: Organization) -> None:
    """Test serializing organization to dict."""
    data = sample_org.to_dict()
    assert data["id"] == "test-org"
    assert data["name"] == "Test Organization"
    assert data["resource_type"] == "organization"
    assert data["public_repos"] == 10


def test_organization_from_dict() -> None:
    """Test deserializing organization from dict."""
    data = {
        "id": "new-org",
        "name": "New Organization",
        "description": "A new org",
        "public_repos": 5,
        "private_repos": 2,
        "members_count": 10,
        "teams_count": 1,
    }
    org = Organization.from_dict(data)
    assert org.id == "new-org"
    assert org.name == "New Organization"
    assert org.public_repos == 5


def test_organization_from_dict_with_dates() -> None:
    """Test deserializing organization with datetime fields."""
    data = {
        "id": "date-org",
        "name": "Date Organization",
        "created_at": "2024-01-01T00:00:00",
        "updated_at": "2024-01-02T00:00:00",
    }
    org = Organization.from_dict(data)
    assert org.id == "date-org"
    assert isinstance(org.created_at, datetime)
    assert isinstance(org.updated_at, datetime)


def test_organization_validation(sample_org: Organization) -> None:
    """Test organization validation."""
    assert sample_org.validate() is True


def test_organization_validation_fails_with_negative_counts() -> None:
    """Test validation fails with negative counts."""
    org = Organization(id="bad-org", public_repos=-1)
    assert org.validate() is False

    org2 = Organization(id="bad-org2", members_count=-5)
    assert org2.validate() is False


def test_organization_equality() -> None:
    """Test organization equality comparison."""
    org1 = Organization(id="org1", name="Org 1")
    org2 = Organization(id="org1", name="Org 1 Updated")
    org3 = Organization(id="org2", name="Org 2")

    assert org1 == org2  # Same ID and type
    assert org1 != org3  # Different ID


def test_organization_hash() -> None:
    """Test organization can be used in sets/dicts."""
    org1 = Organization(id="org1", name="Org 1")
    org2 = Organization(id="org1", name="Org 1 Updated")
    org3 = Organization(id="org2", name="Org 2")

    org_set = {org1, org2, org3}
    assert len(org_set) == 2  # org1 and org2 are the same
