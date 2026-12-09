import logging
from fastapi import APIRouter, HTTPException, status
from fastapi.responses import StreamingResponse
from app.schemas.ai import AiAskRequest, AiAskResponse
from app.services.llm_services import stream_llm

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/ai", tags=["AI"])


@router.post("/ask", response_model=AiAskResponse)
async def ask_question(request: AiAskRequest) -> AiAskResponse:
    """
    Generate a document-grounded answer using the RAG pipeline.
    Collects the output from stream_llm and returns a JSON response.
    """
    try:
        logger.info(
            "RAG ask request received. Question length: %d",
            len(request.question),
        )

        answer_parts = []

        async for part in stream_llm(request.question):
            if part:
                answer_parts.append(part)

        answer = "".join(answer_parts).strip()

        if not answer:
            raise RuntimeError("RAG service returned an empty answer.")

        logger.info("RAG ask request completed successfully.")

        return AiAskResponse(answer=answer)

    except RuntimeError as exc:
        logger.exception("RAG ask service failed: %s", exc)

        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Ai Service is Currently Unavailable",
        ) from exc


@router.post("/ask/stream")
async def ask_question_stream(request: AiAskRequest):
    """
    Return the RAG response through StreamingResponse.
    """
    logger.info(
        "RAG streaming request received. Question length: %d",
        len(request.question),
    )

    return StreamingResponse(
        stream_llm(request.question),
        media_type="text/plain; charset=utf-8",
    )
