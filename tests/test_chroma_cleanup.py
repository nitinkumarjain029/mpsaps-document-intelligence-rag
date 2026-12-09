
from chromadb import EphemeralClient

from app.vectorstore import chroma_service


def test_delete_document_chunks_removes_only_target_document(
    monkeypatch,
):
    # Temporary in-memory ChromaDB; production data is untouched.
    test_client = EphemeralClient()

    test_collection = test_client.create_collection(
        name="cleanup_test",
        metadata={"hnsw:space": "cosine"},
    )

    test_collection.add(
        ids=["doc-a_0", "doc-a_1", "doc-b_0"],
        documents=[
            "Document A chunk 1",
            "Document A chunk 2",
            "Document B chunk 1",
        ],
        embeddings=[
            [0.1, 0.2],
            [0.2, 0.3],
            [0.4, 0.5],
        ],
        metadatas=[
            {"document_id": "doc-a"},
            {"document_id": "doc-a"},
            {"document_id": "doc-b"},
        ],
    )

    # Route the real service function to the temporary collection.
    monkeypatch.setattr(
        chroma_service,
        "collection",
        test_collection,
    )

    # Call the actual application function.
    chroma_service.delete_document_chunks("doc-a")

    remaining = test_collection.get(
        include=["metadatas"],
    )

    assert set(remaining["ids"]) == {"doc-b_0"}
    assert remaining["metadatas"][0]["document_id"] == "doc-b"
    assert test_collection.count() == 1


def test_delete_document_chunks_rejects_empty_document_id():
    import pytest

    with pytest.raises(
        ValueError,
        match="document_id cannot be empty",
    ):
        chroma_service.delete_document_chunks(" ")