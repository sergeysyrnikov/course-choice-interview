from unittest.mock import AsyncMock

from fastapi.testclient import TestClient

from app.application.services.interview_service import ProcessAnswerResult
from app.domain.models.llm_completion import LlmTokenUsage


def test_process_answer_api_returns_token_usage(client: TestClient, container) -> None:
    mock_service = AsyncMock()
    mock_service.process_answer.return_value = ProcessAnswerResult(
        feedback="Расскажите подробнее о критериях выбора.",
        tokens=LlmTokenUsage(prompt_tokens=98, completion_tokens=22),
        finished=False,
    )

    with container.interview_service.override(mock_service):
        response = client.post(
            "/api/v1/interviews/answers",
            json={
                "answer": "Выбрал по цене",
                "question": "Расскажите, как вы выбирали последний онлайн-курс?",
            },
            headers={"X-API-Key": "test-api-key"},
        )

    assert response.status_code == 200
    assert response.json() == {
        "feedback": "Расскажите подробнее о критериях выбора.",
        "finished": False,
        "tokens": {
            "prompt_tokens": 98,
            "completion_tokens": 22,
            "total_tokens": 120,
        },
    }
    mock_service.process_answer.assert_called_once()


def test_process_answer_api_accepts_follow_up_context(client: TestClient, container) -> None:
    mock_service = AsyncMock()
    mock_service.process_answer.return_value = ProcessAnswerResult(
        feedback="Спасибо за ответ!",
        tokens=LlmTokenUsage(prompt_tokens=140, completion_tokens=15),
        finished=True,
    )

    with container.interview_service.override(mock_service):
        response = client.post(
            "/api/v1/interviews/answers",
            json={
                "answer": "Сравнивал отзывы.",
                "question": "Расскажите, как вы выбирали последний онлайн-курс?",
                "initial_answer": "По цене.",
                "clarifying_question": "Какие ещё критерии?",
            },
            headers={"X-API-Key": "test-api-key"},
        )

    assert response.status_code == 200
    assert response.json()["finished"] is True
    assert response.json()["feedback"] == "Спасибо за ответ!"


def test_process_answer_api_rejects_missing_api_key(client: TestClient, container) -> None:
    mock_service = AsyncMock()

    with container.interview_service.override(mock_service):
        response = client.post(
            "/api/v1/interviews/answers",
            json={
                "answer": "Выбрал по цене",
                "question": "Расскажите, как вы выбирали последний онлайн-курс?",
            },
        )

    assert response.status_code == 401
    mock_service.process_answer.assert_not_called()


def test_process_answer_api_rejects_invalid_api_key(client: TestClient, container) -> None:
    mock_service = AsyncMock()

    with container.interview_service.override(mock_service):
        response = client.post(
            "/api/v1/interviews/answers",
            json={
                "answer": "Выбрал по цене",
                "question": "Расскажите, как вы выбирали последний онлайн-курс?",
            },
            headers={"X-API-Key": "wrong-key"},
        )

    assert response.status_code == 401
    mock_service.process_answer.assert_not_called()
