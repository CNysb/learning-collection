import json
from collections.abc import AsyncGenerator
from typing import Protocol

import httpx

from agent_lab.config import settings
from agent_lab.models.custom_exception import LLMUpstreamError


class LLMClient(Protocol):
    async def complete(self, question: str) -> str: ...

    def stream_complete(self, question: str) -> AsyncGenerator[str, None]: ...


class ChatClient(Protocol):
    async def chat_with_tools(
        self, messages: list[dict], tools: list[dict]
    ) -> dict: ...


class OllamaClient:
    async def complete(self, question: str) -> str:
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

    async def stream_complete(self, question: str) -> AsyncGenerator[str, None]:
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

    async def chat_with_tools(self, messages: list[dict], tools: list[dict]) -> dict:
        try:
            async with httpx.AsyncClient(timeout=60) as client:
                r = await client.post(
                    settings.ollama_url,
                    json={
                        "model": settings.model,
                        "messages": messages,
                        "tools": tools,
                        "stream": False,
                        "think": False,
                    },
                )
                r.raise_for_status()
                return r.json()["message"]
        except httpx.HTTPError as e:
            raise LLMUpstreamError(str(e)) from e
