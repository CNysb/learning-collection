import asyncio

from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

app = FastAPI()


class AskRequest(BaseModel):
    question: str


@app.get("/health")
def health():
    return {"OK": True}


@app.post("/ask")
async def ask(req: AskRequest):
    return {"answer": f"You asked: {req.question}"}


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
