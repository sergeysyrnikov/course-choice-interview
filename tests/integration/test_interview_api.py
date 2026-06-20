from unittest.mock import AsyncMock

from fastapi.testclient import TestClient

from app.application.services.interview_service import ProcessAnswerResult
from app.domain.models.llm_completion import LlmTokenUsage


def test_process_answer_api_returns_token_usage(client: TestClient, container) -> None:
    mock_service = AsyncMock()
    mock_service.process_answer.return_value = ProcessAnswerResult(
        feedback="Расскажите подробнее о критериях выбора.",
        tokens=LlmTokenUsage(prompt_tokens=98, completion_tokens=22),
    )

    with container.interview_service.override(mock_service):
        response = client.post(
            "/api/v1/interviews/answers",
            json={"answer": "Выбрал по цене"},
            headers={"X-API-Key": "test-api-key"},
        )

    assert response.status_code == 200
    assert response.json() == {
        "feedback": "Расскажите подробнее о критериях выбора.",
        "tokens": {
            "prompt_tokens": 98,
            "completion_tokens": 22,
            "total_tokens": 120,
        },
    }
    mock_service.process_answer.assert_called_once()


def test_process_answer_api_rejects_missing_api_key(client: TestClient, container) -> None:
    mock_service = AsyncMock()

    with container.interview_service.override(mock_service):
        response = client.post(
            "/api/v1/interviews/answers",
            json={"answer": "Выбрал по цене"},
        )

    assert response.status_code == 401
    mock_service.process_answer.assert_not_called()


def test_process_answer_api_rejects_invalid_api_key(client: TestClient, container) -> None:
    mock_service = AsyncMock()

    with container.interview_service.override(mock_service):
        response = client.post(
            "/api/v1/interviews/answers",
            json={"answer": "Выбрал по цене"},
            headers={"X-API-Key": "wrong-key"},
        )

    assert response.status_code == 401
    mock_service.process_answer.assert_not_called()
