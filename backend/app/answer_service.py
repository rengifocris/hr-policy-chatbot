from dataclasses import dataclass
from typing import Literal, Protocol, Sequence

from app.policy_loader import PolicyDocument


AnswerStatus = Literal["answered", "not_found", "off_topic"]
UNKNOWN_ANSWER = "I do not know based on the HR policy documents available to me."


@dataclass(frozen=True)
class ModelAnswer:
    answer: str
    sources: list[str]
    status: AnswerStatus


@dataclass(frozen=True)
class PolicyAnswer:
    answer: str
    sources: list[str]
    status: AnswerStatus


class PolicyAnswerModel(Protocol):
    def answer_question(
        self,
        question: str,
        documents: Sequence[PolicyDocument],
    ) -> ModelAnswer: ...


class PolicyAnswerService:
    def __init__(
        self,
        model: PolicyAnswerModel,
        documents: Sequence[PolicyDocument],
    ) -> None:
        self._model = model
        self._documents = list(documents)
        self._valid_source_names = {document.name for document in self._documents}

    def answer(self, question: str) -> PolicyAnswer:
        model_answer = self._model.answer_question(question, self._documents)

        if model_answer.status in {"not_found", "off_topic"}:
            return PolicyAnswer(
                answer=model_answer.answer,
                sources=[],
                status=model_answer.status,
            )

        if model_answer.status != "answered":
            return self._unknown_answer()

        validated_sources = [
            source
            for source in model_answer.sources
            if source in self._valid_source_names
        ]
        if not validated_sources:
            return self._unknown_answer()

        return PolicyAnswer(
            answer=model_answer.answer,
            sources=validated_sources,
            status="answered",
        )

    def _unknown_answer(self) -> PolicyAnswer:
        return PolicyAnswer(
            answer=UNKNOWN_ANSWER,
            sources=[],
            status="not_found",
        )
