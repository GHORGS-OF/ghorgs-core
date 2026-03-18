"""
Tests for configuration management.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from ghorgs_core.config import GhorgsConfig, OrgConfig, get_token_for_org, load_config


def test_org_config_defaults() -> None:
    """Test OrgConfig has sensible defaults."""
    config = OrgConfig(name="test-org")
    assert config.name == "test-org"
    assert config.provider == "github_rest"
    assert config.url == "https://api.github.com"
    assert config.storage == "sqlite"


def test_ghorgs_config_defaults() -> None:
    """Test GhorgsConfig has sensible defaults."""
    config = GhorgsConfig()
    assert config.server_host == "0.0.0.0"
    assert config.server_port == 8000
    assert config.debug is False
    assert config.organizations == []


def test_load_config_default_when_no_file() -> None:
    """Test loading config raises error when explicit path doesn't exist."""
    with pytest.raises(FileNotFoundError, match="Config file not found"):
        load_config("/nonexistent/path/config.yaml")


def test_get_token_for_org_from_direct() -> None:
    """Test getting token from direct config."""
    org_config = OrgConfig(name="test-org", token="direct-token")
    token = get_token_for_org(org_config)
    assert token == "direct-token"


def test_get_token_for_org_from_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Test getting token from environment variable."""
    monkeypatch.setenv("TEST_TOKEN_ENV", "env-token")
    org_config = OrgConfig(name="test-org", token_env="TEST_TOKEN_ENV")
    token = get_token_for_org(org_config)
    assert token == "env-token"


def test_get_token_for_org_prefers_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Test that env token is preferred over direct token."""
    monkeypatch.setenv("TEST_TOKEN_ENV", "env-token")
    org_config = OrgConfig(
        name="test-org", token="direct-token", token_env="TEST_TOKEN_ENV"
    )
    token = get_token_for_org(org_config)
    assert token == "env-token"


def test_get_token_for_org_none_when_not_set() -> None:
    """Test that None is returned when no token configured."""
    org_config = OrgConfig(name="test-org")
    token = get_token_for_org(org_config)
    assert token is None
