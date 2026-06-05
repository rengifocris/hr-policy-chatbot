from collections.abc import Sequence
from typing import cast

from app.answer_service import (
    UNKNOWN_ANSWER,
    AnswerStatus,
    ModelAnswer,
    PolicyAnswerService,
)
from app.policy_loader import PolicyDocument


class FakeModel:
    def __init__(self, answer: ModelAnswer) -> None:
        self.answer = answer
        self.seen_question: str | None = None
        self.seen_documents: Sequence[PolicyDocument] | None = None

    def answer_question(
        self,
        question: str,
        documents: Sequence[PolicyDocument],
    ) -> ModelAnswer:
        self.seen_question = question
        self.seen_documents = documents
        return self.answer


def sample_documents() -> list[PolicyDocument]:
    return [
        PolicyDocument(
            name="annual-leave-policy.md",
            content="Full-time employees receive 25 days of annual leave.",
        ),
        PolicyDocument(
            name="sickness-absence-policy.md",
            content="Sickness absence over seven days requires a fit note.",
        ),
    ]


def test_answer_service_returns_answered_status_with_valid_sources() -> None:
    model = FakeModel(
        ModelAnswer(
            answer="Full-time employees receive 25 days of annual leave.",
            sources=["annual-leave-policy.md"],
            status="answered",
        )
    )
    service = PolicyAnswerService(model=model, documents=sample_documents())

    response = service.answer("How many days of annual leave do I get?")

    assert response.status == "answered"
    assert response.sources == ["annual-leave-policy.md"]
    assert model.seen_question == "How many days of annual leave do I get?"
    assert model.seen_documents == sample_documents()


def test_answer_service_returns_not_found_with_no_sources() -> None:
    model = FakeModel(
        ModelAnswer(
            answer="I do not know based on the HR policy documents available to me.",
            sources=["annual-leave-policy.md"],
            status="not_found",
        )
    )
    service = PolicyAnswerService(model=model, documents=sample_documents())

    response = service.answer("What is the company pension contribution?")

    assert response.status == "not_found"
    assert response.sources == []


def test_answer_service_returns_off_topic_with_no_sources() -> None:
    model = FakeModel(
        ModelAnswer(
            answer="I can only answer questions about the HR policy documents.",
            sources=["annual-leave-policy.md"],
            status="off_topic",
        )
    )
    service = PolicyAnswerService(model=model, documents=sample_documents())

    response = service.answer("Can you help me pick a holiday destination?")

    assert response.status == "off_topic"
    assert response.sources == []


def test_answer_service_removes_hallucinated_source_names() -> None:
    model = FakeModel(
        ModelAnswer(
            answer="Full-time employees receive 25 days of annual leave.",
            sources=["annual-leave-policy.md", "made-up-policy.md"],
            status="answered",
        )
    )
    service = PolicyAnswerService(model=model, documents=sample_documents())

    response = service.answer("How many days of annual leave do I get?")

    assert response.status == "answered"
    assert response.sources == ["annual-leave-policy.md"]


def test_answer_service_converts_answer_without_valid_sources_to_not_found() -> None:
    model = FakeModel(
        ModelAnswer(
            answer="The company pension contribution is 5 percent.",
            sources=["pension-policy.md"],
            status="answered",
        )
    )
    service = PolicyAnswerService(model=model, documents=sample_documents())

    response = service.answer("What is the company pension contribution?")

    assert response.status == "not_found"
    assert response.sources == []


def test_answer_service_fails_closed_for_invalid_model_status() -> None:
    model = FakeModel(
        ModelAnswer(
            answer="This malformed answer should not be returned.",
            sources=["annual-leave-policy.md"],
            status=cast(AnswerStatus, "unsupported"),
        )
    )
    service = PolicyAnswerService(model=model, documents=sample_documents())

    response = service.answer("How many days of annual leave do I get?")

    assert response.status == "not_found"
    assert response.answer == UNKNOWN_ANSWER
    assert response.sources == []
