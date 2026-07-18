from __future__ import annotations

from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    question: str = Field(..., min_length=1, description="User question for the notes assistant")


class AnswerSource(BaseModel):
    filename: str
    chunk_id: int
    chunk_text: str | None = None


class QueryResponse(BaseModel):
    answer: str
    sources: list[AnswerSource]

    model_config = {
        "populate_by_name": True,
        "extra": "forbid",
    }
