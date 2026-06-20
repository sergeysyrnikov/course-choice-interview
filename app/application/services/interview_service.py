"""Interview service."""

from dataclasses import dataclass

from app.domain.interfaces.llm.openrouter import IOpenRouterClient
from app.domain.models.llm_completion import LlmTokenUsage

_INITIAL_SYSTEM_PROMPT = (
    "Ты — исследователь короткого интервью о выборе онлайн-курса.\n"
    "Реши, достаточен ли ответ респондента или нужен ровно один уточняющий вопрос.\n"
    "Ответ ДОСТАТОЧЕН (FINISH), если назван хотя бы один способ выбора: рекомендация, цена, отзывы, "
    "программа, преподаватель, бренд, пробный урок, сравнение вариантов.\n"
    "Короткий ответ в одно предложение может быть достаточным; «по совету друга» или «по цене» — это FINISH.\n"
    "CLARIFY только если ответ пустой («не знаю», «как-то»), без намёка на способ выбора или не по теме курса.\n"
    "Не проси деталей ради любопытства — уточняй только явно пустые ответы.\n"
    "По умолчанию выбирай FINISH, а не CLARIFY.\n"
    "Формат: первая строка — CLARIFY или FINISH; со второй строки — благодарность или один уточняющий вопрос."
)

_FOLLOW_UP_SYSTEM_PROMPT = (
    "Ты — исследователь короткого интервью о выборе онлайн-курса.\n"
    "Респондент уже ответил на уточняющий вопрос.\n"
    "Поблагодари за ответ и заверши интервью.\n"
    "Не задавай новых вопросов."
)


@dataclass(frozen=True)
class ProcessAnswerCommand:
    """Command to process a user's answer to the interview question."""

    answer: str
    question: str
    initial_answer: str | None = None
    clarifying_question: str | None = None


@dataclass(frozen=True)
class ProcessAnswerResult:
    """Result of processing a user's interview answer."""

    feedback: str
    tokens: LlmTokenUsage
    finished: bool


def _format_initial_user_message(question: str, answer: str) -> str:
    return f"Вопрос: {question}\n\nОтвет респондента: {answer}"


def _format_follow_up_user_message(
    question: str,
    initial_answer: str,
    clarifying_question: str,
    answer: str,
) -> str:
    return (
        f"Вопрос: {question}\n\n"
        f"Первый ответ респондента: {initial_answer}\n\n"
        f"Уточняющий вопрос исследователя: {clarifying_question}\n\n"
        f"Ответ респондента: {answer}"
    )


def _parse_initial_llm_response(text: str) -> tuple[str, bool]:
    stripped = text.strip()
    lines = stripped.split("\n", 1)
    action = lines[0].strip().upper()
    feedback = lines[1].strip() if len(lines) > 1 else stripped

    if action == "FINISH":
        return feedback, True
    if action == "CLARIFY":
        return feedback, False

    finished = not feedback.rstrip().endswith("?")
    return feedback, finished


def _follow_up_context(command: ProcessAnswerCommand) -> tuple[str, str] | None:
    if command.initial_answer is None or command.clarifying_question is None:
        return None
    return command.initial_answer, command.clarifying_question


class InterviewService:
    """Service for handling interview logic."""

    def __init__(self, llm_client: IOpenRouterClient) -> None:
        self._llm_client = llm_client

    async def process_answer(self, command: ProcessAnswerCommand) -> ProcessAnswerResult:
        """Process the user's answer using the LLM and return the feedback.

        Args:
            command: The command containing the user's answer and optional follow-up context.

        Returns:
            LLM feedback, token usage, and whether the interview is finished.
        """
        follow_up = _follow_up_context(command)
        if follow_up is not None:
            initial_answer, clarifying_question = follow_up
            payload = {
                "messages": [
                    {"role": "system", "content": _FOLLOW_UP_SYSTEM_PROMPT},
                    {
                        "role": "user",
                        "content": _format_follow_up_user_message(
                            question=command.question,
                            initial_answer=initial_answer,
                            clarifying_question=clarifying_question,
                            answer=command.answer,
                        ),
                    },
                ]
            }
            completion = await self._llm_client.complete(payload)
            return ProcessAnswerResult(
                feedback=completion.text.strip(),
                tokens=completion.tokens,
                finished=True,
            )

        payload = {
            "messages": [
                {"role": "system", "content": _INITIAL_SYSTEM_PROMPT},
                {"role": "user", "content": _format_initial_user_message(command.question, command.answer)},
            ]
        }

        completion = await self._llm_client.complete(payload)
        feedback, finished = _parse_initial_llm_response(completion.text)
        return ProcessAnswerResult(
            feedback=feedback,
            tokens=completion.tokens,
            finished=finished,
        )
