from uuid import uuid4

from fastapi.testclient import TestClient

from app import main


def make_fake_model(monkeypatch):
    calls = []

    async def fake_model(messages, *, article_text=None):
        calls.append((messages, article_text))
        return main.TutorResponse(
            reply_en=f"Reply {len(calls)}", polished_version="", corrections=[],
            useful_phrases=[], follow_up_en="What's your view?",
        )

    monkeypatch.setattr(main, "ask_model", fake_model)
    return calls


def test_lost_response_retry_and_snapshot(monkeypatch):
    calls = make_fake_model(monkeypatch)
    with TestClient(main.app) as client:
        session_id = client.post("/api/session", json={"article_text": "The train left at noon."}).json()["session_id"]
        req = {"session_id": session_id, "message": "At noon.", "request_id": str(uuid4())}
        first = client.post("/api/chat", json=req)
        original = first.json()
        second = client.post("/api/chat", json=req)
        assert first.status_code == second.status_code == 200
        assert second.json() == original
        assert len(calls) == 2  # opening + one answer
        assert client.post("/api/chat", json={**req, "message": "Different."}).status_code == 409
        snapshot = client.get(f"/api/session/{session_id}")
        assert snapshot.headers["cache-control"] == "no-store"
        assert snapshot.json()["turns"] == [
            {"answer": req["message"], "request_id": req["request_id"], "feedback": original}
        ]
        assert client.delete(f"/api/session/{session_id}").status_code == 200
        assert client.get(f"/api/session/{session_id}").status_code == 404


def test_complete_thirty_turns_and_retry_last_without_reopening(monkeypatch):
    calls = make_fake_model(monkeypatch)
    with TestClient(main.app) as client:
        sid = client.post("/api/session").json()["session_id"]
        try:
            for i in range(30):
                req = {"session_id": sid, "message": f"Answer {i+1}.", "request_id": str(uuid4())}
                result = client.post("/api/chat", json=req)
                assert result.status_code == 200
                assert result.json()["phase"] == ("comprehension" if i == 0 else "discussion")
            assert client.post("/api/chat", json=req).json() == result.json()
            assert client.post("/api/chat", json={**req, "request_id": str(uuid4())}).status_code == 429
            assert len(calls) == 31
            snap = client.get(f"/api/session/{sid}").json()
            assert len(snap["turns"]) == snap["turn_limit"] == 30
            assert snap["turns"][0]["answer"] == "Answer 1."
            assert snap["turns"][-1]["answer"] == "Answer 30."
        finally:
            client.delete(f"/api/session/{sid}")
