import json
from collections.abc import AsyncGenerator

import httpx

from agent_lab.config import settings
from agent_lab.models.custom_exception import LLMUpstreamError


async def complete(question: str) -> str:
    try:
        async with httpx.AsyncClient(timeout=60) as client:
            r = await client.post(
                settings.ollama_url,
                json={
                    "model": settings.model,
                    "messages": [{"role": "user", "content": question}],
                    "stream": False,
                    "think": False,
                },
            )
            r.raise_for_status()
            return r.json()["message"]["content"]
    except httpx.HTTPError as e:
        raise LLMUpstreamError(str(e)) from e


async def stream_complete(question: str) -> AsyncGenerator[str]:
    try:
        async with (
            httpx.AsyncClient(timeout=None) as client,
            client.stream(
                "POST",
                settings.ollama_url,
                json={
                    "model": settings.model,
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

    except httpx.HTTPError as e:
        raise LLMUpstreamError(str(e)) from e
