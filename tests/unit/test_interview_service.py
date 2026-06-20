from unittest.mock import AsyncMock

import pytest

from app.application.services.interview_service import InterviewService, ProcessAnswerCommand
from app.domain.models.llm_completion import LlmCompletionResult, LlmTokenUsage


@pytest.mark.asyncio
async def test_process_answer_returns_feedback_and_token_usage() -> None:
    llm_client = AsyncMock()
    llm_client.complete.return_value = LlmCompletionResult(
        text="Спасибо за подробный ответ!",
        tokens=LlmTokenUsage(prompt_tokens=120, completion_tokens=35),
    )
    service = InterviewService(llm_client=llm_client)

    result = await service.process_answer(ProcessAnswerCommand(answer="Я сравнивал отзывы и цены."))

    assert result.feedback == "Спасибо за подробный ответ!"
    assert result.tokens.prompt_tokens == 120
    assert result.tokens.completion_tokens == 35
    assert result.tokens.total_tokens == 155
    llm_client.complete.assert_called_once()
