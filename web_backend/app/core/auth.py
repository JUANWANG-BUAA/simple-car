"""
Authentication helpers for optional token-based protection.
"""

from __future__ import annotations

import hmac
import os
from typing import Optional

from fastapi import HTTPException, Request

AUTH_TOKEN_ENV = "SIMPLECAR_AUTH_TOKEN"


def get_configured_auth_token() -> Optional[str]:
    """Return the configured auth token, or None when auth is disabled."""
    token = os.getenv(AUTH_TOKEN_ENV, "").strip()
    return token or None


def is_auth_required() -> bool:
    """Whether token auth is enabled for this process."""
    return get_configured_auth_token() is not None


def get_auth_status_payload() -> dict[str, bool]:
    """Expose the auth requirement to the frontend bootstrap flow."""
    return {"required": is_auth_required()}


def extract_bearer_token(header_value: Optional[str]) -> Optional[str]:
    """Parse a Bearer token from an Authorization header."""
    if not header_value:
        return None

    scheme, _, token = header_value.partition(" ")
    if scheme.lower() != "bearer":
        return None

    token = token.strip()
    return token or None


def is_token_valid(token: Optional[str]) -> bool:
    """Validate a token against the configured secret."""
    configured = get_configured_auth_token()
    if configured is None:
        return True
    if not token:
        return False
    return hmac.compare_digest(configured, token)


def require_http_auth(request: Request) -> None:
    """Raise an HTTP 401 when a protected request lacks a valid token."""
    if not is_auth_required() or request.method == "OPTIONS":
        return

    token = extract_bearer_token(request.headers.get("Authorization"))
    if is_token_valid(token):
        return

    raise HTTPException(
        status_code=401,
        detail="Unauthorized",
        headers={"WWW-Authenticate": "Bearer"},
    )
