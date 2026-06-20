from unittest.mock import AsyncMock

import pytest

from app.application.services.interview_service import InterviewService, ProcessAnswerCommand
from app.domain.models.llm_completion import LlmCompletionResult, LlmTokenUsage

_INTERVIEW_QUESTION = "Расскажите, как вы выбирали последний онлайн-курс?"


@pytest.mark.asyncio
async def test_process_answer_returns_feedback_and_token_usage_on_finish() -> None:
    llm_client = AsyncMock()
    llm_client.complete.return_value = LlmCompletionResult(
        text="FINISH\nСпасибо за подробный ответ!",
        tokens=LlmTokenUsage(prompt_tokens=120, completion_tokens=35),
    )
    service = InterviewService(llm_client=llm_client)

    result = await service.process_answer(
        ProcessAnswerCommand(answer="Я сравнивал отзывы и цены.", question=_INTERVIEW_QUESTION)
    )

    assert result.feedback == "Спасибо за подробный ответ!"
    assert result.finished is True
    assert result.tokens.prompt_tokens == 120
    assert result.tokens.completion_tokens == 35
    assert result.tokens.total_tokens == 155
    llm_client.complete.assert_called_once()
    payload = llm_client.complete.call_args.args[0]
    assert _INTERVIEW_QUESTION in payload["messages"][1]["content"]
    assert "Я сравнивал отзывы и цены." in payload["messages"][1]["content"]


@pytest.mark.asyncio
async def test_process_answer_returns_clarifying_question_when_superficial() -> None:
    llm_client = AsyncMock()
    llm_client.complete.return_value = LlmCompletionResult(
        text="CLARIFY\nРасскажите подробнее, какие критерии вы сравнивали?",
        tokens=LlmTokenUsage(prompt_tokens=90, completion_tokens=20),
    )
    service = InterviewService(llm_client=llm_client)

    result = await service.process_answer(ProcessAnswerCommand(answer="По цене.", question=_INTERVIEW_QUESTION))

    assert result.feedback == "Расскажите подробнее, какие критерии вы сравнивали?"
    assert result.finished is False
    llm_client.complete.assert_called_once()


@pytest.mark.asyncio
async def test_process_follow_up_answer_always_finishes() -> None:
    llm_client = AsyncMock()
    llm_client.complete.return_value = LlmCompletionResult(
        text="Спасибо, это было полезно!",
        tokens=LlmTokenUsage(prompt_tokens=150, completion_tokens=18),
    )
    service = InterviewService(llm_client=llm_client)

    result = await service.process_answer(
        ProcessAnswerCommand(
            answer="Сравнивал отзывы и программу курса.",
            question=_INTERVIEW_QUESTION,
            initial_answer="По цене.",
            clarifying_question="Расскажите подробнее, какие критерии вы сравнивали?",
        )
    )

    assert result.feedback == "Спасибо, это было полезно!"
    assert result.finished is True
    llm_client.complete.assert_called_once()
    payload = llm_client.complete.call_args.args[0]
    assert _INTERVIEW_QUESTION in payload["messages"][-1]["content"]
    assert "Сравнивал отзывы и программу курса." in payload["messages"][-1]["content"]
