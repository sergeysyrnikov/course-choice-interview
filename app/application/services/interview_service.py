"""Interview service."""

from dataclasses import dataclass

from app.domain.interfaces.llm.openrouter import IOpenRouterClient
from app.domain.models.llm_completion import LlmTokenUsage


@dataclass(frozen=True)
class ProcessAnswerCommand:
    """Command to process a user's answer to the interview question."""

    answer: str


@dataclass(frozen=True)
class ProcessAnswerResult:
    """Result of processing a user's interview answer."""

    feedback: str
    tokens: LlmTokenUsage


class InterviewService:
    """Service for handling interview logic."""

    def __init__(self, llm_client: IOpenRouterClient) -> None:
        self._llm_client = llm_client

    async def process_answer(self, command: ProcessAnswerCommand) -> ProcessAnswerResult:
        """Process the user's answer using the LLM and return the feedback.

        Args:
            command: The command containing the user's answer.

        Returns:
            LLM feedback and token usage for the request.
        """
        system_prompt = (
            "Ты — исследователь. Если ответ респондента поверхностный — задай ОДИН уточняющий вопрос. "
            "Если ответ подробный — поблагодари и заверши."
        )

        payload = {
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": command.answer},
            ]
        }

        completion = await self._llm_client.complete(payload)
        return ProcessAnswerResult(feedback=completion.text, tokens=completion.tokens)
