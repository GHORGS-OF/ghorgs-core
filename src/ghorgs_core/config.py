"""
Configuration management for ghorgs-core.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field


class OrgConfig(BaseModel):
    """Configuration for a single organization."""

    name: str = Field(..., description="Organization name")
    provider: str = Field("github_rest", description="Provider type")
    token_env: str | None = Field(None, description="Environment variable for auth token")
    token: str | None = Field(None, description="Direct auth token (not recommended)")
    url: str = Field("https://api.github.com", description="API base URL")
    storage: str = Field("sqlite", description="Storage backend")
    storage_path: str | None = Field(None, description="Storage file path")


class GhorgsConfig(BaseModel):
    """Root configuration for ghorgs-core."""

    organizations: list[OrgConfig] = Field(default_factory=list)
    server_host: str = Field("0.0.0.0", description="Server bind address")
    server_port: int = Field(8000, description="Server port")
    debug: bool = Field(False, description="Debug mode")


def load_config(config_path: str | Path | None = None) -> GhorgsConfig:
    """
    Load configuration from YAML file.
    
    Args:
        config_path: Path to config file. Defaults to config/orgs.yaml
        
    Returns:
        Parsed configuration
        
    Raises:
        FileNotFoundError: If config file doesn't exist
        ValueError: If config is invalid
    """
    if config_path is None:
        # Try to find config relative to package or cwd
        candidates = [
            Path("config/orgs.yaml"),
            Path("config/ghorgs.yaml"),
            Path.cwd() / "config/orgs.yaml",
        ]
        for candidate in candidates:
            if candidate.exists():
                config_path = candidate
                break
        else:
            # Return default empty config if no file found
            return GhorgsConfig()

    config_path = Path(config_path)
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")

    with open(config_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}

    return GhorgsConfig(**data)


def get_token_for_org(org_config: OrgConfig) -> str | None:
    """
    Get authentication token for an organization.
    
    Args:
        org_config: Organization configuration
        
    Returns:
        Auth token or None
    """
    # Prefer environment variable over direct token
    if org_config.token_env:
        return os.getenv(org_config.token_env)
    return org_config.token
