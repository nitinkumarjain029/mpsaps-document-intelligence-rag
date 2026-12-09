import chromadb
from pathlib import Path

CHROMA_PATH = Path("data/chroma")

client = chromadb.PersistentClient(
    path=str(CHROMA_PATH)
)

collection = client.get_or_create_collection(
    name="company_documents",
    metadata={"hnsw:space": "cosine"},
)

def delete_document_chunks(document_id: str) -> None:
    """Delete chunks belonging to one specific document only."""

    if not document_id or not document_id.strip():
        raise ValueError("document_id cannot be empty.")

    collection.delete(
        where={"document_id": document_id}
    )



def store_chunks(
    chunks: list[str],
    embeddings: list[list[float]],
    document_id: str,
    content_hash: str,
    source: str,
) -> None:
    """Store document chunks, embeddings, and metadata."""

    if len(chunks) != len(embeddings):
        raise ValueError(
            "Each chunk must have one embedding."
        )

    if not chunks:
        return

    ids = [
        f"{document_id}_{i}"
        for i in range(len(chunks))
    ]

    collection.upsert(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=[
            {"source": source, "chunk_index": i, "document_id": document_id,"content_hash": content_hash,}
            for i in range(len(chunks))
        ],
    )



def search_chunks(
    query_embedding: list[float],
    n_results: int = 3,
) -> list[str]:
    """Retrieve relevant document chunks and log their distances."""

    if not query_embedding:
        raise ValueError("Query embedding cannot be empty.")

    if collection.count() == 0:
        return []

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(n_results, collection.count()),
        include=["documents", "metadatas", "distances"],
    )

    documents = results.get("documents") or [[]]
    metadatas = results.get("metadatas") or [[]]
    distances = results.get("distances") or [[]]

    for document, metadata, distance in zip(
        documents[0], metadatas[0], distances[0]
    ):
        print(f"\n[RAG] Distance: {distance}")
        print(f"[RAG] Source: {metadata.get('source', 'unknown')}")
        print(f"[RAG] Chunk: {document}")

    return documents[0]





def search_chunks_with_scores(
    query_embedding: list[float],
    n_results: int = 3,
    max_distance: float = 0.55,
) -> list[dict]:
    total_chunks = collection.count()

    if total_chunks == 0:
        return []

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(n_results, total_chunks),
        include=["documents", "metadatas", "distances"],
    )

    documents = results.get("documents", [[]])[0] or []
    metadatas = results.get("metadatas", [[]])[0] or []
    distances = results.get("distances", [[]])[0] or []

    relevant_chunks = []

    for document, metadata, distance in zip(
        documents, metadatas, distances
    ):
        if not document or distance is None:
            continue


        print(
            f"\nRAG candidate | distance={distance:.4f}"
            f" | source={(metadata or {}).get('source', 'unknown')}"
            f" | chunk_index={(metadata or {}).get('chunk_index')}"
            f"\nText preview: {document[:500]!r}\n"
        )


        # Lower cosine distance generally means a closer match.
        if distance > max_distance:
            continue

        metadata = metadata or {}

        relevant_chunks.append({
            "text": document,
            "source": metadata.get("source", "unknown"),
            "distance": float(distance),
            "document_id": metadata.get("document_id"),
            "chunk_index": metadata.get("chunk_index"),
        })

    return relevant_chunks
