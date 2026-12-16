import asyncio
import json

from fastapi.testclient import TestClient

from agent_lab.config import settings
from agent_lab.main import app
from agent_lab.models.custom_exception import LLMUpstreamError


def test_health():
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"OK": True}


def test_ask_rejects_missing_question():
    client = TestClient(app)
    r = client.post("/ask", json={})
    assert r.status_code == 422
    assert "question" in r.json()["detail"][0]["loc"]


def test_ask_rejects_invalid_json():
    client = TestClient(app)
    r = client.post("/ask", content="not a json")
    assert r.status_code == 422


def test_ask_rejects_empty_question():
    client = TestClient(app)
    r = client.post("/ask", json={"question": ""})
    assert r.status_code == 422


def test_ask_rejects_too_long():
    client = TestClient(app)
    r = client.post("/ask", json={"question": "a" * 201})
    assert r.status_code == 422


def test_ask_with_model(monkeypatch):
    async def fake(question):
        return f"fake: {question}"

    monkeypatch.setattr("agent_lab.main.complete", fake)
    client = TestClient(app)
    r = client.post("/ask", json={"question": "hi"})
    assert r.status_code == 200
    assert r.json() == {"answer": "fake: hi"}


def test_ask_rejects_blank(monkeypatch):
    async def fake(question):
        return f"fake: {question}"

    monkeypatch.setattr("agent_lab.main.complete", fake)
    client = TestClient(app)
    r = client.post("/ask", json={"question": "   "})
    assert r.status_code == 422


def test_ask_strips_whitespace(monkeypatch):
    async def fake(question):
        return f"fake: {question}"

    monkeypatch.setattr("agent_lab.main.complete", fake)
    client = TestClient(app)
    r = client.post("/ask", json={"question": "   hi   "})
    assert r.status_code == 200
    assert r.json() == {"answer": "fake: hi"}


def test_stream_with_model(monkeypatch):
    async def fake(question):
        yield "h"
        yield "i"

    monkeypatch.setattr("agent_lab.main.stream_complete", fake)
    client = TestClient(app)

    with client.stream("POST", "/stream", json={"question": "hello"}) as r:
        body = "".join(r.iter_text())

    assert r.status_code == 200
    tokens = [
        json.loads(line[6:])["token"]
        for line in body.splitlines()
        if line.startswith("data: ")
    ]
    assert "".join(tokens) == "hi"


def test_stream_first_token_timeout(monkeypatch):
    monkeypatch.setattr(settings, "first_token_timeout", 0.05)

    async def slow(question):
        await asyncio.sleep(1)
        yield "late"

    monkeypatch.setattr("agent_lab.main.stream_complete", slow)

    client = TestClient(app)
    r = client.post("/stream", json={"question": "hi"})
    assert r.status_code == 504


def test_ask_timeout(monkeypatch):
    monkeypatch.setattr(settings, "first_token_timeout", 0.05)

    async def slow(q):
        await asyncio.sleep(1)
        return "late"

    monkeypatch.setattr("agent_lab.main.complete", slow)
    client = TestClient(app)
    r = client.post("/ask", json={"question": "hi"})
    assert r.status_code == 504


def test_ask_response_model(monkeypatch):
    async def fake(q):
        return "ok"

    monkeypatch.setattr("agent_lab.main.complete", fake)
    client = TestClient(app)
    r = client.post("/ask", json={"question": "hi"})
    assert r.status_code == 200
    assert r.json() == {"answer": "ok"}


def test_stream_heartbeat(monkeypatch):
    monkeypatch.setattr(settings, "heartbeat_interval", 0.05)

    async def slow(q):
        yield "a"
        await asyncio.sleep(0.15)
        yield "b"

    monkeypatch.setattr("agent_lab.main.stream_complete", slow)

    client = TestClient(app)

    with client.stream("POST", "/stream", json={"question": "hi"}) as r:
        body = "".join(r.iter_text())

    assert ": ping" in body

    tokens = [
        json.loads(line[6:])["token"]
        for line in body.splitlines()
        if line.startswith("data: ")
    ]

    assert tokens[0] == "a"
    assert "b" in tokens


def test_ask_upstream_error(monkeypatch):
    async def boom(q):
        raise LLMUpstreamError("boom")

    monkeypatch.setattr("agent_lab.main.complete", boom)
    client = TestClient(app)

    r = client.post("/ask", json={"question": "hi"})
    assert r.status_code == 502


def test_stream_upstream_error(monkeypatch):
    async def boom(q):
        raise LLMUpstreamError("boom")
        yield

    monkeypatch.setattr("agent_lab.main.stream_complete", boom)

    client = TestClient(app)
    r = client.post("/stream", json={"question": "hi"})
    assert r.status_code == 502
