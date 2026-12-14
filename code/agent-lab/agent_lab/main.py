import asyncio
import json

from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field, field_validator

from agent_lab.model_integrate import complete, stream_complete

FIRST_TOKEN_TIMEOUT = 10.0

app = FastAPI()


class AskRequest(BaseModel):
    question: str = Field(
        min_length=1, max_length=200, description="The question to ask the model."
    )

    @field_validator("question")
    @classmethod
    def strip_question(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("question cannot be empty or whitespace")
        return v


@app.get("/health")
def health():
    return {"OK": True}


@app.post("/ask")
async def ask(req: AskRequest) -> dict:
    try:
        async with asyncio.timeout(FIRST_TOKEN_TIMEOUT):
            answer = await complete(req.question)
    except TimeoutError:
        raise HTTPException(status_code=504, detail="LLM timeout")
    return {"answer": answer}


@app.post("/stream")
async def stream(req: AskRequest):
    agen = stream_complete(req.question)

    try:
        first = await asyncio.wait_for(agen.__anext__(), timeout=FIRST_TOKEN_TIMEOUT)
    except TimeoutError:
        await agen.aclose()
        raise HTTPException(status_code=504, detail="LLM first token timeout")
    except StopAsyncIteration:
        raise HTTPException(status_code=502, detail="LLM returned empty stream")

    async def body():
        try:
            yield f"data: {json.dumps({'token': first}, ensure_ascii=False)}\n\n"

            async for chunk in agen:
                yield f"data: {json.dumps({'token': chunk}, ensure_ascii=False)}\n\n"

        finally:
            await agen.aclose()

    return StreamingResponse(
        body(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
