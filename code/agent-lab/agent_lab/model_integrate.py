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

