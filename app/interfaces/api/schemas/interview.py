"""Schemas for the interview API."""

from pydantic import BaseModel, Field

from app.domain.models.llm_completion import LlmTokenUsage


class AnswerInDto(BaseModel):
    """Data transfer object for submitting an answer."""

    answer: str = Field(
        ...,
        description="Ответ респондента",
        min_length=1,
    )


class TokenUsageOutDto(BaseModel):
    """Token usage breakdown for an LLM completion."""

    prompt_tokens: int = Field(..., description="Токены на входе (prompt)")
    completion_tokens: int = Field(..., description="Токены на выходе (completion)")
    total_tokens: int = Field(..., description="Сумма prompt и completion")

    @classmethod
    def from_domain(cls, tokens: LlmTokenUsage) -> "TokenUsageOutDto":
        return cls(
            prompt_tokens=tokens.prompt_tokens,
            completion_tokens=tokens.completion_tokens,
            total_tokens=tokens.total_tokens,
        )


class FeedbackOutDto(BaseModel):
    """Data transfer object for the LLM feedback."""

    feedback: str = Field(
        ...,
        description="Ответ от ИИ-исследователя",
    )
    tokens: TokenUsageOutDto = Field(
        ...,
        description="Расход токенов LLM по этому запросу",
    )
