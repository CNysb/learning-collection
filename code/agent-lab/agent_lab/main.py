import asyncio
import json

from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field, field_validator

from agent_lab.model_integrate import complete, stream_complete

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
    return {"answer": await complete(req.question)}


async def token_stream():
    for token in ["This", " is", " a", " streamed", " response."]:
        yield f"data:{token}\n\n"
        await asyncio.sleep(0.2)


@app.post("/stream")
async def stream(req: AskRequest):
    async def sse():
        async for chunk in stream_complete(req.question):
            yield f"data: {json.dumps({'token': chunk}, ensure_ascii=False)}\n\n"

    return StreamingResponse(
        sse(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
