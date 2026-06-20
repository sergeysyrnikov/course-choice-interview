"""Schemas for the interview API."""

from pydantic import BaseModel, Field, model_validator

from app.domain.models.llm_completion import LlmTokenUsage


class AnswerInDto(BaseModel):
    """Data transfer object for submitting an answer."""

    answer: str = Field(
        ...,
        description="Ответ респондента",
        min_length=1,
    )
    question: str = Field(
        ...,
        description="Текст исходного вопроса интервью",
        min_length=1,
    )
    initial_answer: str | None = Field(
        None,
        description="Первоначальный ответ респондента (для второго шага интервью)",
    )
    clarifying_question: str | None = Field(
        None,
        description="Уточняющий вопрос исследователя (для второго шага интервью)",
    )

    @model_validator(mode="after")
    def validate_follow_up_context(self) -> "AnswerInDto":
        has_initial = self.initial_answer is not None
        has_question = self.clarifying_question is not None
        if has_initial != has_question:
            msg = "initial_answer and clarifying_question must be provided together"
            raise ValueError(msg)
        if self.initial_answer is not None and not self.initial_answer.strip():
            msg = "initial_answer must not be empty"
            raise ValueError(msg)
        if self.clarifying_question is not None and not self.clarifying_question.strip():
            msg = "clarifying_question must not be empty"
            raise ValueError(msg)
        return self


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
    finished: bool = Field(
        ...,
        description="True, если интервью завершено; False, если задан уточняющий вопрос",
    )
    tokens: TokenUsageOutDto = Field(
        ...,
        description="Расход токенов LLM по этому запросу",
    )
