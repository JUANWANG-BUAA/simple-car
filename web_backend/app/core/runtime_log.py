"""Backend-wide logger handle shared between the app lifespan and API modules.

Lives in core (not app.main) so API modules can import it without creating an
api -> main import cycle.
"""
from __future__ import annotations

from typing import Any

_backend_logger: Any | None = None


def set_backend_logger(logger: Any | None) -> None:
    """Store the backend logger created during app startup."""
    global _backend_logger
    _backend_logger = logger


def get_backend_logger() -> Any | None:
    """Return the backend logger, or None before startup / after shutdown."""
    return _backend_logger
