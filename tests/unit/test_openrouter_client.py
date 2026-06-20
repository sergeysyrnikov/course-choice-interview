from unittest.mock import AsyncMock

import httpx
import pytest

from app.core.config.openrouter import OpenRouterSettings
from app.domain.exceptions import LLMUnavailableError
from app.infrastructure.llm.openrouter_client import OpenRouterClient, _extract_upstream_error_message


@pytest.fixture
def mock_logger() -> AsyncMock:
    logger = AsyncMock()
    logger.warning = AsyncMock()
    return logger


def test_extract_upstream_error_message_parses_openrouter_json() -> None:
    response = httpx.Response(
        401,
        json={"error": {"message": "Missing Authentication header", "code": 401}},
    )

    assert _extract_upstream_error_message(response) == "Missing Authentication header"


@pytest.mark.asyncio
async def test_complete_raises_when_api_key_not_configured(mock_logger: AsyncMock) -> None:
    client = OpenRouterClient(OpenRouterSettings(api_key=""), logger=mock_logger)

    with pytest.raises(LLMUnavailableError, match="openrouter_api_key_missing"):
        await client.complete({"messages": [{"role": "user", "content": "test"}]})

    mock_logger.warning.assert_awaited_once()


@pytest.mark.asyncio
async def test_complete_logs_warning_on_http_error(mock_logger: AsyncMock, mocker) -> None:
    client = OpenRouterClient(OpenRouterSettings(api_key="test-key"), logger=mock_logger)
    response = httpx.Response(
        401,
        json={"error": {"message": "Invalid API key", "code": 401}},
        request=httpx.Request("POST", "https://openrouter.ai/api/v1/chat/completions"),
    )
    mocker.patch(
        "app.infrastructure.llm.openrouter_client.httpx.AsyncClient.post",
        return_value=response,
    )

    with pytest.raises(LLMUnavailableError, match="HTTP 401: Invalid API key"):
        await client.complete({"messages": [{"role": "user", "content": "test"}]})

    mock_logger.warning.assert_awaited_once()


@pytest.mark.asyncio
async def test_complete_sends_temperature_from_settings(mock_logger: AsyncMock, mocker) -> None:
    client = OpenRouterClient(
        OpenRouterSettings(api_key="test-key", temperature=0.2),
        logger=mock_logger,
    )
    response = httpx.Response(
        200,
        json={
            "choices": [{"message": {"content": "ok"}}],
            "usage": {"prompt_tokens": 1, "completion_tokens": 1},
        },
        request=httpx.Request("POST", "https://openrouter.ai/api/v1/chat/completions"),
    )
    post_mock = mocker.patch(
        "app.infrastructure.llm.openrouter_client.httpx.AsyncClient.post",
        return_value=response,
    )

    await client.complete({"messages": [{"role": "user", "content": "test"}]})

    assert post_mock.call_args.kwargs["json"]["temperature"] == 0.2
