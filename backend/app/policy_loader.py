from dataclasses import dataclass
from pathlib import Path


REQUIRED_POLICY_FILENAMES: tuple[str, ...] = (
    "annual-leave-policy.md",
    "sickness-absence-policy.md",
    "parental-leave-policy.md",
    "remote-working-policy.md",
    "expenses-travel-policy.md",
)


@dataclass(frozen=True)
class PolicyDocument:
    name: str
    content: str


def default_policy_dir() -> Path:
    return Path(__file__).resolve().parents[2] / "policies"


def load_policy_documents(policy_dir: Path | None = None) -> list[PolicyDocument]:
    directory = policy_dir or default_policy_dir()
    documents: list[PolicyDocument] = []

    for filename in REQUIRED_POLICY_FILENAMES:
        path = directory / filename
        content = path.read_text(encoding="utf-8").strip()
        documents.append(PolicyDocument(name=filename, content=content))

    return documents

