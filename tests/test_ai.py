
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


async def fake_stream_response(question: str):
    yield "FastAPI is a Python web framework."


async def failing_stream_response(question: str):
    raise RuntimeError("RAG service unavailable")
    yield ""


def test_ask_ai_success():
    with patch(
        "app.routers.ai.stream_llm",
        side_effect=fake_stream_response,
    ) as mock_rag:

        response = client.post(
            "/ai/ask",
            json={"question": "What is FastAPI?"},
        )

    assert response.status_code == 200
    assert response.json() == {
        "answer": "FastAPI is a Python web framework."
    }

    mock_rag.assert_called_once_with("What is FastAPI?")


def test_ask_ai_empty_question():
    response = client.post(
        "/ai/ask",
        json={"question": ""},
    )

    assert response.status_code == 422


def test_ask_ai_service_unavailable():
    with patch(
        "app.routers.ai.stream_llm",
        side_effect=failing_stream_response,
    ):
        response = client.post(
            "/ai/ask",
            json={"question": "What is FastAPI?"},
        )

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "Ai Service is Currently Unavailable"
    )


def test_ask_ai_stream_success():
    with patch(
        "app.routers.ai.stream_llm",
        side_effect=fake_stream_response,
    ) as mock_rag:

        response = client.post(
            "/ai/ask/stream",
            json={"question": "What is FastAPI?"},
        )

    assert response.status_code == 200
    assert response.text == "FastAPI is a Python web framework."

    mock_rag.assert_called_once_with("What is FastAPI?")
