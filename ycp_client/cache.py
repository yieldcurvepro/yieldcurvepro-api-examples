"""Simple file-cache helpers for optional local API response caching."""

from __future__ import annotations

from pathlib import Path


CACHE_DIR = Path(".cache")


def ensure_cache_dir() -> Path:
    """Create and return the local cache directory."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    return CACHE_DIR
