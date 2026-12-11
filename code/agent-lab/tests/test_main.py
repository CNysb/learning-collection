from fastapi.testclient import TestClient

from agent_lab.main import app


def test_health():
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"OK": True}


def test_ask():
    client = TestClient(app)
    r = client.post("/ask", json={"question": "hi"})
    assert r.status_code == 200
    assert r.json()["answer"] == "You asked: hi"


def test_stream():
    client = TestClient(app)
    with client.stream("GET", "/stream") as r:
        body = "".join(r.iter_text())
    assert r.status_code == 200
    assert body.count("data:") == 5
    assert "data:This" in body


def test_ask_rejects_missing_question():
    client = TestClient(app)
    r = client.post("/ask", json={})
    assert r.status_code == 422
    assert "question" in r.json()["detail"][0]["loc"]


def test_ask_rejects_invalid_json():
    client = TestClient(app)
    r = client.post("/ask", content="not a json")
    assert r.status_code == 422
