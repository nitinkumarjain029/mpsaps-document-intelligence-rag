
import hashlib
import uuid
from pathlib import Path

from sqlalchemy.orm import Session

from app.db.models import Document
from app.services.pdf_service import extract_text_from_pdf
from app.services.chunk_service import split_text_into_chunks
from app.services.embedding_service import generate_embedding
from app.vectorstore.chroma_service import (
    store_chunks,
    delete_document_chunks,
)


async def ingest_pdf(
    pdf_path: str,
    db: Session,
) -> dict:
    """Extract, chunk, embed, and persist a PDF document."""

    path = Path(pdf_path)

    if not path.is_file():
        raise FileNotFoundError(f"PDF file not found: {path}")

    # Step 1: Calculate a stable hash of the PDF content.
    content_hash = hashlib.sha256(path.read_bytes()).hexdigest()

    # Step 2: Skip documents that are already indexed.
    existing_document = (
        db.query(Document)
        .filter(
            Document.content_hash == content_hash,
            Document.status == "completed",
        )
        .first()
    )

    if existing_document:
        return {
            "document_id": existing_document.id,
            "source": existing_document.filename,
            "chunks_created": existing_document.chunk_count,
            "status": "already_indexed",
            "duplicate": True,
        }

    # Step 3: Reuse a failed record if the same PDF is retried.
    failed_document = (
        db.query(Document)
        .filter(
            Document.content_hash == content_hash,
            Document.status == "failed",
        )
        .first()
    )

    if failed_document:
        document = failed_document
        document_id = document.id

        # Remove only chunks belonging to this document.
        delete_document_chunks(document_id)

        document.filename = path.name
        document.status = "pending"
        document.chunk_count = 0

        db.commit()
        db.refresh(document)

    else:
        document_id = str(uuid.uuid4())

        document = Document(
            id=document_id,
            filename=path.name,
            content_hash=content_hash,
            status="pending",
            chunk_count=0,
        )

        db.add(document)
        db.commit()
        db.refresh(document)

    try:
        # Step 4: Extract text and create chunks.
        text = extract_text_from_pdf(str(path))
        chunks = split_text_into_chunks(text)

        if not chunks:
            raise ValueError("No chunks generated from the PDF.")

        # Step 5: Generate embeddings.
        embeddings = []

        for chunk in chunks:
            embedding = await generate_embedding(chunk)
            embeddings.append(embedding)

        # Step 6: Store chunks in ChromaDB.
        store_chunks(
            chunks=chunks,
            embeddings=embeddings,
            source=path.name,
            document_id=document_id,
            content_hash=content_hash,
        )

        # Step 7: Mark the document as completed.
        document.status = "completed"
        document.chunk_count = len(chunks)

        db.commit()

        return {
            "document_id": document_id,
            "source": path.name,
            "chunks_created": len(chunks),
            "chunks_stored": len(chunks),
            "status": "completed",
            "duplicate": False,
        }

    except Exception:
        # Clean up only this document's chunks.
        try:
            delete_document_chunks(document_id)
        except Exception:
            pass

        db.rollback()

        # Mark the document as failed.
        try:
            failed_document = db.get(Document, document_id)

            if failed_document:
                failed_document.status = "failed"
                db.commit()
        except Exception:
            db.rollback()

        raise
