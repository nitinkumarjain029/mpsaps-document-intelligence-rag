
import asyncio
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.db.models import Document
from app.services import ingestion_service


def test_completed_document_is_not_reindexed(
    tmp_path, monkeypatch
):
    pdf_path = tmp_path / "policy.pdf"
    pdf_path.write_bytes(b"fake pdf content")

    existing = Document(
        id="existing-document",
        filename="policy.pdf",
        content_hash="test-hash",
        status="completed",
        chunk_count=5,
    )

    db = MagicMock()
    query = db.query.return_value
    query.filter.return_value.first.return_value = existing

    monkeypatch.setattr(
        ingestion_service.hashlib,
        "sha256",
        lambda _: MagicMock(
            hexdigest=lambda: "test-hash"
        ),
    )

    result = asyncio.run(
        ingestion_service.ingest_pdf(
            str(pdf_path), db
        )
    )

    assert result["status"] == "already_indexed"
    assert result["duplicate"] is True
    assert result["document_id"] == "existing-document"
    assert result["chunks_created"] == 5


def test_missing_pdf_raises_error():
    db = MagicMock()

    with pytest.raises(FileNotFoundError):
        asyncio.run(
            ingestion_service.ingest_pdf(
                "missing-file.pdf", db
            )
        )


def test_failed_document_is_reused(
    tmp_path, monkeypatch
):
    pdf_path = tmp_path / "policy.pdf"
    pdf_path.write_bytes(b"fake pdf content")

    failed = Document(
        id="retry-document",
        filename="policy.pdf",
        content_hash="test-hash",
        status="failed",
        chunk_count=0,
    )

    db = MagicMock()
    query = db.query.return_value
    query.filter.return_value.first.side_effect = [
        None,
        failed,
    ]
    db.get.return_value = failed

    monkeypatch.setattr(
        ingestion_service.hashlib,
        "sha256",
        lambda _: MagicMock(
            hexdigest=lambda: "test-hash"
        ),
    )

    delete_mock = MagicMock()
    store_mock = MagicMock()

    monkeypatch.setattr(
        ingestion_service,
        "delete_document_chunks",
        delete_mock,
    )
    monkeypatch.setattr(
        ingestion_service,
        "extract_text_from_pdf",
        MagicMock(
            return_value="Annual leave policy"
        ),
    )
    monkeypatch.setattr(
        ingestion_service,
        "split_text_into_chunks",
        MagicMock(
            return_value=["Annual leave policy"]
        ),
    )
    monkeypatch.setattr(
        ingestion_service,
        "generate_embedding",
        AsyncMock(return_value=[0.1, 0.2]),
    )
    monkeypatch.setattr(
        ingestion_service,
        "store_chunks",
        store_mock,
    )

    result = asyncio.run(
        ingestion_service.ingest_pdf(
            str(pdf_path), db
        )
    )

    assert result["document_id"] == "retry-document"
    assert result["status"] == "completed"
    assert result["duplicate"] is False
    assert result["chunks_created"] == 1
    assert result["chunks_stored"] == 1
    assert failed.status == "completed"
    assert failed.chunk_count == 1

    delete_mock.assert_called_once_with("retry-document")
    store_mock.assert_called_once()


def test_document_content_hash_is_indexed():
    hash_column = Document.__table__.c.content_hash

    assert hash_column.index is True



def test_partial_ingestion_failure_cleans_up_chunks(
    tmp_path, monkeypatch
):
    pdf_path = tmp_path / "policy.pdf"
    pdf_path.write_bytes(b"fake pdf content")

    document = Document(
        id="failure-document",
        filename="policy.pdf",
        content_hash="test-hash",
        status="pending",
        chunk_count=0,
    )

    db = MagicMock()
    query = db.query.return_value
    query.filter.return_value.first.side_effect = [
        None,
        None,
    ]
    db.get.return_value = document

    monkeypatch.setattr(
        ingestion_service.hashlib,
        "sha256",
        lambda _: MagicMock(
            hexdigest=lambda: "test-hash",
        ),
    )

    monkeypatch.setattr(
        ingestion_service,
        "extract_text_from_pdf",
        MagicMock(return_value="Test PDF content"),
    )
    monkeypatch.setattr(
        ingestion_service,
        "split_text_into_chunks",
        MagicMock(return_value=["Test PDF content"]),
    )
    monkeypatch.setattr(
        ingestion_service,
        "generate_embedding",
        AsyncMock(return_value=[0.1, 0.2]),
    )

    cleanup = MagicMock()
    monkeypatch.setattr(
        ingestion_service,
        "delete_document_chunks",
        cleanup,
    )

    monkeypatch.setattr(
        ingestion_service,
        "store_chunks",
        MagicMock(
            side_effect=RuntimeError(
                "Simulated ChromaDB failure"
            ),
        ),
    )

    with pytest.raises(
        RuntimeError,
        match="Simulated ChromaDB failure",
    ):
        asyncio.run(
            ingestion_service.ingest_pdf(
                str(pdf_path), db
            )
        )

    cleanup.assert_called_once()

    cleaned_document_id = cleanup.call_args.args[0]

    assert cleaned_document_id == document.id or (
        isinstance(cleaned_document_id, str)
        and len(cleaned_document_id) == 36
    )
