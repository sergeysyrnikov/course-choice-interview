"""API key authentication dependency."""

import secrets
from typing import Annotated

from fastapi import Header, HTTPException, status

API_KEY_HEADER = "X-API-Key"


def _expected_api_key() -> str:
    from app.core.config.settings import settings

    return settings.security.api_key


async def verify_api_key(
    x_api_key: Annotated[str | None, Header(alias=API_KEY_HEADER)] = None,
) -> None:
    """Проверяет API-ключ в заголовке запроса."""
    expected_key = _expected_api_key()
    if not expected_key:
        return

    if x_api_key is None or not secrets.compare_digest(x_api_key, expected_key):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key",
        )
