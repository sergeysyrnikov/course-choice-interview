"""Interview routes."""

from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends

from app.application.services.interview_service import InterviewService, ProcessAnswerCommand
from app.core.di.containers import Container
from app.interfaces.api.dependencies.api_key import verify_api_key
from app.interfaces.api.schemas.interview import AnswerInDto, FeedbackOutDto, TokenUsageOutDto

router = APIRouter(
    prefix="/interviews",
    tags=["interviews"],
    dependencies=[Depends(verify_api_key)],
)


@router.post(
    "/answers",
    response_model=FeedbackOutDto,
    summary="Обработать ответ респондента",
    description=(
        "Отправляет ответ пользователя в LLM-исследователь. "
        "На первом шаге — уточняющий вопрос или благодарность; "
        "на втором (с initial_answer и clarifying_question) — только благодарность и завершение."
    ),
)
@inject
async def process_answer(
    payload: AnswerInDto,
    service: InterviewService = Depends(Provide[Container.interview_service]),
) -> FeedbackOutDto:
    """Обрабатывает ответ пользователя с помощью LLM."""
    command = ProcessAnswerCommand(
        answer=payload.answer,
        question=payload.question,
        initial_answer=payload.initial_answer,
        clarifying_question=payload.clarifying_question,
    )
    result = await service.process_answer(command)
    return FeedbackOutDto(
        feedback=result.feedback,
        finished=result.finished,
        tokens=TokenUsageOutDto.from_domain(result.tokens),
    )
