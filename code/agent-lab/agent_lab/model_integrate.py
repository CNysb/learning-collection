import json
from collections.abc import AsyncGenerator

import httpx

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen3.5:9b"


async def complete(question: str) -> str:
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "messages": [{"role": "user", "content": question}],
                "stream": False,
                "think": False,
            },
        )
        r.raise_for_status()
        return r.json()["message"]["content"]


async def stream_complete(question: str) -> AsyncGenerator[str]:
    async with (
        httpx.AsyncClient(timeout=None) as client,
        client.stream(
            "POST",
            OLLAMA_URL,
            json={
                "model": MODEL,
                "messages": [{"role": "user", "content": question}],
                "stream": True,
                "think": False,
            },
        ) as r,
    ):
        r.raise_for_status()
        async for line in r.aiter_lines():
            if not line:
                continue
            data = json.loads(line)
            if data.get("done"):
                break
            content = data.get("message", {}).get("content", "")
            if content:
                yield content
