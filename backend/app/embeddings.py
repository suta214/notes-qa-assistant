from __future__ import annotations

import json
import logging
from typing import Any

import numpy as np
from openai import OpenAI

from app.config import OPENAI_API_KEY, OPENAI_EMBEDDING_MODEL, OPENAI_PLACEHOLDER_KEY

logger = logging.getLogger(__name__)
openai_client = (
    OpenAI(api_key=OPENAI_API_KEY)
    if OPENAI_API_KEY and OPENAI_API_KEY != OPENAI_PLACEHOLDER_KEY
    else None
)


class OpenAIConfigurationError(Exception):
    pass


def encode_text(text: str) -> list[float]:
    if not text or not text.strip():
        raise ValueError("Text must not be empty when creating an embedding.")
    if not OPENAI_API_KEY or OPENAI_API_KEY == "your-openai-api-key-here":
        raise OpenAIConfigurationError(
            "OpenAI API key is not configured or contains a placeholder value. "
            "Set OPENAI_API_KEY in backend/.env or environment."
        )
    if not openai_client:
        raise OpenAIConfigurationError(
            "OpenAI client could not be initialized. Check OPENAI_API_KEY in backend/.env or environment."
        )

    try:
        response = openai_client.embeddings.create(model=OPENAI_EMBEDDING_MODEL, input=text)
        embedding = response.data[0].embedding
        if not isinstance(embedding, list):
            raise ValueError("Unexpected embedding format from OpenAI.")
        return [float(value) for value in embedding]
    except Exception:
        logger.exception("Embedding generation failed")
        raise


def load_embedding(embedding_json: str) -> list[float]:
    return json.loads(embedding_json)


def normalize_vector(vector: list[float]) -> np.ndarray:
    array = np.asarray(vector, dtype=np.float32)
    norm = np.linalg.norm(array)
    return array / norm if norm and norm > 0 else array


def similarity(vector_a: list[float], vector_b: list[float]) -> float:
    if not vector_a or not vector_b:
        return 0.0
    try:
        a = normalize_vector(vector_a)
        b = normalize_vector(vector_b)
        return float(np.dot(a, b))
    except Exception as error:
        logging.exception("Error computing similarity")
        return 0.0
