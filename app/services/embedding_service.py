
import httpx

OLLAMA_EMBED_URL = "http://localhost:11434/api/embed"
EMBEDDING_MODEL = "nomic-embed-text"


async def generate_embedding(text: str) -> list[float]:
    """Generate an embedding vector for a text using Ollama."""

    if not text or not text.strip():
        raise ValueError("Text cannot be empty.")

    payload = {
        "model": EMBEDDING_MODEL,
        "input": text,
    }

    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                OLLAMA_EMBED_URL,
                json=payload,
            )
            response.raise_for_status()

            result = response.json()
            return result["embeddings"][0]

    except httpx.HTTPError as exc:
        raise RuntimeError(
            "Unable to generate embedding using Ollama."
        ) from exc
