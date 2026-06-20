"""OpenRouter LLM client implementation using httpx."""

from typing import Any

import httpx

from app.core.config.openrouter import OpenRouterSettings
from app.domain.exceptions import LLMUnavailableError
from app.domain.interfaces.llm.openrouter import IOpenRouterClient
from app.domain.models.llm_completion import LlmCompletionResult, LlmTokenUsage

_OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"


class OpenRouterClient(IOpenRouterClient):
    """Calls OpenRouter chat completions API via httpx."""

    def __init__(self, settings: OpenRouterSettings) -> None:
        self._settings = settings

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
        payload = {
            "model": self._settings.model,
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
            raise LLMUnavailableError(reason="request timed out") from exc
        except httpx.HTTPStatusError as exc:
            raise LLMUnavailableError(reason=f"HTTP {exc.response.status_code}: {exc.response.text[:200]}") from exc
        except httpx.RequestError as exc:
            raise LLMUnavailableError(reason=str(exc)) from exc

        data = response.json()
        text: str = data["choices"][0]["message"]["content"]
        usage = data.get("usage", {})
        tokens = LlmTokenUsage(
            prompt_tokens=usage.get("prompt_tokens", 0),
            completion_tokens=usage.get("completion_tokens", 0),
        )
        return LlmCompletionResult(text=text, tokens=tokens)
