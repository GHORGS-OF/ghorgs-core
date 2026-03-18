"""
Provider abstractions for data sources.
"""

from __future__ import annotations

from .base import Provider
from .github_rest import GitHubRESTProvider

__all__ = ["Provider", "GitHubRESTProvider"]
