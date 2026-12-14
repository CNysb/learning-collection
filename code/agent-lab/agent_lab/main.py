import asyncio

from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from agent_lab.model_integrate import complete

app = FastAPI()


class AskRequest(BaseModel):
    question: str = Field(
        min_length=1, max_length=200, description="The question to ask the model."
    )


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


@app.get("/stream")
async def stream():
    return StreamingResponse(
        token_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
