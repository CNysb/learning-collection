from pydantic import BaseModel, Field


class AskResponse(BaseModel):
    answer: str = Field(min_length=1)
