from __future__ import annotations

import logging

from openai import OpenAI

from app.config import OPENAI_CHAT_MODEL, OPENAI_API_KEY, OPENAI_PLACEHOLDER_KEY

logger = logging.getLogger(__name__)
openai_client = (
    OpenAI(api_key=OPENAI_API_KEY)
    if OPENAI_API_KEY and OPENAI_API_KEY != OPENAI_PLACEHOLDER_KEY
    else None
)


class OpenAIConfigurationError(Exception):
    pass


def generate_answer(question: str, chunks: list["Chunk"]) -> str:
    if not OPENAI_API_KEY or OPENAI_API_KEY == "your-openai-api-key-here":
        raise OpenAIConfigurationError(
            "OpenAI API key is not configured or contains a placeholder value. "
            "Set OPENAI_API_KEY in backend/.env or environment."
        )
    if not openai_client:
        raise OpenAIConfigurationError(
            "OpenAI client could not be initialized. Check OPENAI_API_KEY in backend/.env or environment."
        )

    system_prompt = (
        "You are an assistant that answers questions using only the provided markdown snippets. "
        "If the answer is not present in the snippets, respond with exactly: I don't know. "
        "Do not invent facts. Include no explanations beyond the answer."
    )

    context_text = "\n\n".join(
        f"Filename: {chunk.document.filename}\nChunk ID: {chunk.id}\nContent:\n{chunk.chunk_text}"
        for chunk in chunks
    )

    user_prompt = (
        f"Question: {question}\n\n"
        "Use only the content above to answer. If the answer cannot be found, say exactly 'I don't know.'"
    )

    logger.debug(
        "LLM prompt constructed for %d chunks with context length %d",
        len(chunks),
        len(context_text),
    )
    logger.debug("LLM user prompt preview: %s", user_prompt[:200])

    try:
        response = openai_client.chat.completions.create(
            model=OPENAI_CHAT_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"{context_text}\n\n{user_prompt}"},
            ],
            temperature=0.0,
            max_tokens=512,
        )
        answer = response.choices[0].message.content.strip()
        if not answer:
            return "I don't know."
        return answer
    except Exception:
        logger.exception("Chat generation failed")
        raise
