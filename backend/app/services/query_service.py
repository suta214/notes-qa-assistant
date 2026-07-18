from __future__ import annotations

import logging

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app import embeddings, llm, retrieval
from app.models import Chunk, Document
from app.schemas import AnswerSource
from app.config import SIMILARITY_THRESHOLD, MAX_RETRIEVAL_K

logger = logging.getLogger(__name__)


class ServiceError(Exception):
    def __init__(self, detail: str, status_code: int = 500) -> None:
        super().__init__(detail)
        self.detail = detail
        self.status_code = status_code


def answer_question(question: str, db: Session) -> tuple[str, list[AnswerSource]]:
    if not question or not question.strip():
        raise ValueError("Question must not be empty.")

    total_chunks = db.scalar(select(func.count()).select_from(Chunk)) or 0
    if total_chunks == 0:
        raise ServiceError("Knowledge base is empty. Run ingest.py to load markdown notes.", status_code=503)

    try:
        query_embedding = embeddings.encode_text(question)
    except (embeddings.OpenAIConfigurationError, llm.OpenAIConfigurationError) as error:
        logger.error("OpenAI configuration error: %s", error)
        raise ServiceError(str(error), status_code=503) from error
    except ValueError as error:
        logger.warning("Invalid question or configuration: %s", error)
        raise ServiceError(str(error), status_code=400)
    except Exception as error:
        logger.error("Embedding service failed: %s", error)
        raise ServiceError("Embedding service failed.", status_code=502) from error

    results = retrieval.retrieve_top_chunks(db, query_embedding, k=MAX_RETRIEVAL_K)

    if not results:
        logger.info("No chunks retrieved for query")
        return "I don't know.", []

    top_score = results[0]["score"]
    retrieved_ids = [result["chunk"].id for result in results]
    logger.info(
        "Retrieved %d chunks; top_score=%.6f; chunk_ids=%s",
        len(results),
        top_score,
        retrieved_ids,
    )

    if top_score < SIMILARITY_THRESHOLD:
        logger.info("Similarity score below threshold: %s", top_score)
        return "I don't know.", []

    chunks = [result["chunk"] for result in results]
    try:
        answer = llm.generate_answer(question, chunks)
    except llm.OpenAIConfigurationError as error:
        logger.error("OpenAI configuration error: %s", error)
        raise ServiceError(str(error), status_code=503) from error
    except Exception as error:
        logger.error("Chat generation failed: %s", error)
        raise ServiceError("OpenAI chat generation failed.", status_code=502) from error

    sources = [
        AnswerSource(
            filename=chunk.document.filename,
            chunk_id=chunk.id,
            chunk_text=chunk.chunk_text,
        )
        for chunk in chunks
    ]
    return answer, sources
