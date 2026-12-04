import json

import httpx
import pytest
from fastapi.testclient import TestClient

from app import main


@pytest.fixture
def model_requests(monkeypatch):
    """Capture real request construction without contacting a model or charging for tokens."""
    calls = []

    def respond(request):
        calls.append(json.loads(request.content)["messages"])
        answer = main.TutorResponse(
            reply_en="Let's talk about the article.",
            polished_version="",
            corrections=[],
            useful_phrases=[],
            follow_up_en="What happened?",
        )
        return httpx.Response(200, json={"choices": [{"message": {"content": answer.model_dump_json()}}]})

    original = httpx.AsyncClient
    monkeypatch.setattr(main.httpx, "AsyncClient", lambda **kw: original(transport=httpx.MockTransport(respond), **kw))
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("OPENAI_MODEL", "test-model")
    monkeypatch.setenv("OPENAI_BASE_URL", "https://example.invalid/v1")
    return calls


def test_custom_passage_is_isolated_by_session_and_survives_history_trimming(model_requests):
    passage_a = 'The harbor reopened on Monday. "Hello," said Eva.'
    passage_b = 'A library opened a reading room in April.'
    with TestClient(main.app) as client:
        a = client.post("/api/session", json={"article_text": f"  {passage_a}\n"})
        b = client.post("/api/session", json={"article_text": passage_b})
        sample = client.post("/api/session")
        assert a.status_code == b.status_code == sample.status_code == 200
        a_id, b_id, sample_id = (r.json()["session_id"] for r in (a, b, sample))
        try:
            for _ in range(8):
                assert client.post("/api/chat", json={"session_id": a_id, "message": "It reopened on Monday."}).status_code == 200
            assert client.post("/api/chat", json={"session_id": b_id, "message": "It opened in April."}).status_code == 200
            for index, passage in [(0, passage_a), (1, passage_b), (-2, passage_a), (-1, passage_b)]:
                messages = model_requests[index]
                assert messages[0]["role"] == "system"
                assert passage not in messages[0]["content"]
                assert messages[1]["role"] == "user"
                assert json.loads(messages[1]["content"]) == {"reading_passage": passage}
            assert "Maya" in model_requests[2][0]["content"]
            assert "Maya" not in model_requests[-2][0]["content"]
            assert len(model_requests[-2]) == main.MAX_HISTORY_MESSAGES + 2
        finally:
            for session_id in (a_id, b_id, sample_id):
                assert client.delete(f"/api/session/{session_id}").status_code == 200
        assert a_id not in main.SESSION_ARTICLES
        assert b_id not in main.SESSION_ARTICLES


@pytest.mark.parametrize("passage", ["", " \n ", "a" * (main.MAX_ARTICLE_CHARS + 1)])
def test_invalid_passage_never_calls_model(model_requests, passage):
    with TestClient(main.app) as client:
        response = client.post("/api/session", json={"article_text": passage})
        assert response.status_code == 422
        assert not model_requests
