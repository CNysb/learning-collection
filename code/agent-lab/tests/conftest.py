import pytest

from agent_lab.main import app, get_llm


class FakeLLM:
    def __init__(self, answer="ok", chunks=("a", "b")) -> None:
        self.answer = answer
        self.chunks = chunks

    async def complete(self, question: str):
        return self.answer

    async def stream_complete(self, question: str):
        for chunk in self.chunks:
            yield chunk


@pytest.fixture
def fake_llm():
    fake = FakeLLM()
    app.dependency_overrides[get_llm] = lambda: fake
    yield fake
    app.dependency_overrides.clear()
