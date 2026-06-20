"""OpenRouter LLM client implementation using httpx."""

from typing import Any

import httpx
from aiologger import Logger  # type: ignore[import-untyped]

from app.core.config.openrouter import OpenRouterSettings
from app.domain.exceptions import LLMUnavailableError
from app.domain.interfaces.llm.openrouter import IOpenRouterClient
from app.domain.models.llm_completion import LlmCompletionResult, LlmTokenUsage

_OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"


def _extract_upstream_error_message(response: httpx.Response) -> str:
    try:
        data = response.json()
    except ValueError:
        text = response.text.strip()
        return text[:200] if text else f"HTTP {response.status_code}"

    if isinstance(data, dict):
        error = data.get("error")
        if isinstance(error, dict):
            message = error.get("message")
            if isinstance(message, str) and message:
                return message
        if isinstance(error, str) and error:
            return error

    text = response.text.strip()
    return text[:200] if text else f"HTTP {response.status_code}"


class OpenRouterClient(IOpenRouterClient):
    """Calls OpenRouter chat completions API via httpx."""

    def __init__(self, settings: OpenRouterSettings, logger: Logger) -> None:
        self._settings = settings
        self._logger = logger

    async def complete(self, payload: dict[str, Any]) -> LlmCompletionResult:
        """Send a completion request to OpenRouter.

        Args:
            payload: Must contain at least a ``messages`` key.
                     ``model`` is injected from settings if absent.

        Returns:
            Response text and token usage split into prompt and completion.

        Raises:
            LLMUnavailableError: On connection error, timeout, or non-2xx response.
        """
        if not self._settings.api_key:
            await self._logger.warning("OpenRouter request failed: api key is not configured")
            raise LLMUnavailableError(reason="openrouter_api_key_missing")

        payload = {
            "model": self._settings.model,
            "temperature": self._settings.temperature,
            **payload,
        }
        headers = {
            "Authorization": f"Bearer {self._settings.api_key}",
            "Content-Type": "application/json",
        }
        try:
            async with httpx.AsyncClient(timeout=self._settings.timeout) as client:
                response = await client.post(
                    _OPENROUTER_API_URL,
                    json=payload,
                    headers=headers,
                )
                response.raise_for_status()
        except httpx.TimeoutException as exc:
            await self._logger.warning("OpenRouter request failed: request timed out")
            raise LLMUnavailableError(reason="request timed out") from exc
        except httpx.HTTPStatusError as exc:
            message = _extract_upstream_error_message(exc.response)
            await self._logger.warning(f"OpenRouter request failed: HTTP {exc.response.status_code}: {message}")
            raise LLMUnavailableError(
                reason=f"HTTP {exc.response.status_code}: {message}",
            ) from exc
        except httpx.RequestError as exc:
            await self._logger.warning(f"OpenRouter request failed: {exc}")
            raise LLMUnavailableError(reason=str(exc)) from exc

        data = response.json()
        text: str = data["choices"][0]["message"]["content"]
        usage = data.get("usage", {})
        tokens = LlmTokenUsage(
            prompt_tokens=usage.get("prompt_tokens", 0),
            completion_tokens=usage.get("completion_tokens", 0),
        )
        return LlmCompletionResult(text=text, tokens=tokens)
