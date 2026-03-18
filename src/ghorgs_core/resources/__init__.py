"""
Resource abstractions for GitHub entities.
"""

from __future__ import annotations

from .base import Resource
from .org import Organization

__all__ = ["Resource", "Organization"]
