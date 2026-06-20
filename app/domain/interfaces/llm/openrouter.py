"""Interface for the OpenRouter LLM client."""

from abc import ABC, abstractmethod
from typing import Any

from app.domain.models.llm_completion import LlmCompletionResult


class IOpenRouterClient(ABC):
    """Interface for calling the OpenRouter LLM API."""

    @abstractmethod
    async def complete(self, payload: dict[str, Any]) -> LlmCompletionResult:
        """Send a completion request to the LLM.

        Args:
            payload: The request body (messages, temperature, etc.)

        Returns:
            Response text and token usage (prompt + completion).

        Raises:
            LLMUnavailableError: If the provider is unreachable or returns an error
        """
        ...
