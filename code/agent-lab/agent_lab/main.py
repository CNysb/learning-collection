import asyncio
import json
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, StreamingResponse

from agent_lab.config import settings
from agent_lab.llm import LLMClient, OllamaClient
from agent_lab.models.custom_exception import LLMUpstreamError
from agent_lab.models.request_model import AskRequest
from agent_lab.models.response_model import AskResponse

app = FastAPI()

_llm = OllamaClient()


def get_llm() -> LLMClient:
    return _llm


@app.exception_handler(LLMUpstreamError)
async def llm_upstream_handler(request: Request, exc: LLMUpstreamError):
    return JSONResponse(status_code=502, content={"detail": "LLM upstream error"})


@app.get("/health")
def health():
    return {"OK": True}


@app.post("/ask", response_model=AskResponse)
async def ask(
    req: AskRequest, llm: Annotated[LLMClient, Depends(get_llm)]
) -> AskResponse:
    try:
        async with asyncio.timeout(settings.first_token_timeout):
            answer = await llm.complete(req.question)
    except TimeoutError:
        raise HTTPException(status_code=504, detail="LLM timeout")
    return AskResponse(answer=answer)


@app.post("/stream")
async def stream(
    req: AskRequest, request: Request, llm: Annotated[LLMClient, Depends(get_llm)]
):
    agen = llm.stream_complete(req.question)

    try:
        first = await asyncio.wait_for(
            agen.__anext__(), timeout=settings.first_token_timeout
        )
    except TimeoutError:
        await agen.aclose()
        raise HTTPException(status_code=504, detail="LLM first token timeout")
    except StopAsyncIteration:
        raise HTTPException(status_code=502, detail="LLM returned empty stream")

    async def body():
        queue: asyncio.Queue[str | None] = asyncio.Queue()

        async def producer():
            try:
                async for chunk in agen:
                    await queue.put(chunk)
            finally:
                await queue.put(None)

        task = asyncio.create_task(producer())

        try:
            yield f"data: {json.dumps({'token': first}, ensure_ascii=False)}\n\n"

            while True:
                if await request.is_disconnected():
                    break

                try:
                    chunk = await asyncio.wait_for(
                        queue.get(), timeout=settings.heartbeat_interval
                    )
                except TimeoutError:
                    yield ": ping\n\n"
                    continue
                if chunk is None:
                    break
                yield f"data: {json.dumps({'token': chunk}, ensure_ascii=False)}\n\n"

        finally:
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)
            await agen.aclose()

    return StreamingResponse(
        body(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
