"""
GHORGS Web UI package.

Provides Jinja2 templates and static assets for the web interface.
"""

from __future__ import annotations

__all__ = ["get_templates_dir", "get_static_dir"]

from pathlib import Path


def get_templates_dir() -> Path:
    """Get templates directory path."""
    return Path(__file__).parent / "templates"


def get_static_dir() -> Path:
    """Get static assets directory path."""
    return Path(__file__).parent / "static"
