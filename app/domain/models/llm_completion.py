"""LLM completion value objects."""

from dataclasses import dataclass


@dataclass(frozen=True)
class LlmTokenUsage:
    """Token usage for a single LLM completion request."""

    prompt_tokens: int
    completion_tokens: int

    @property
    def total_tokens(self) -> int:
        return self.prompt_tokens + self.completion_tokens


@dataclass(frozen=True)
class LlmCompletionResult:
    """Text response and token usage from the LLM provider."""

    text: str
    tokens: LlmTokenUsage
