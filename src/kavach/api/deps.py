"""FastAPI dependencies (auth)."""

from __future__ import annotations

from fastapi import Header, HTTPException, status

from kavach.config import get_settings


async def require_api_key(x_api_key: str | None = Header(default=None)) -> None:
    """Require a matching ``X-API-Key`` header when ``KAVACH_API_KEY`` is configured.

    If no key is configured (local dev / tests), auth is open.
    """
    expected = get_settings().api_key
    if expected and x_api_key != expected:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid or missing API key"
        )
