from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.embeddings import load_embedding, similarity
from app.models import Chunk


def retrieve_top_chunks(db: Session, query_embedding: list[float], k: int = 3) -> list[dict[str, Any]]:
    statement = select(Chunk).order_by(Chunk.id)
    rows = db.scalars(statement).all()

    scored_chunks: list[dict[str, Any]] = []
    for chunk in rows:
        chunk_embedding = load_embedding(chunk.embedding)
        score = similarity(query_embedding, chunk_embedding)
        scored_chunks.append({"chunk": chunk, "score": score})

    scored_chunks.sort(key=lambda item: item["score"], reverse=True)
    return scored_chunks[:k]
