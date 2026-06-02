from app.policy_loader import REQUIRED_POLICY_FILENAMES, load_policy_documents


def test_load_policy_documents_discovers_required_policy_files() -> None:
    documents = load_policy_documents()

    assert [document.name for document in documents] == list(REQUIRED_POLICY_FILENAMES)


def test_load_policy_documents_returns_readable_content() -> None:
    documents = load_policy_documents()

    assert all(document.content for document in documents)
    assert "25 days" in documents[0].content
    assert "fit note" in documents[1].content
