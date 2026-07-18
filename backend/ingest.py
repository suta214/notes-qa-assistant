from __future__ import annotations

import json
import logging
import re
import sys
from itertools import chain
from pathlib import Path
from typing import Iterable

from app.config import NOTES_DIR
from app.database import SessionLocal, create_db_and_tables
from app.embeddings import encode_text
from app.models import Chunk, Document

CHUNK_SIZE = 350
CHUNK_OVERLAP = 50


def load_markdown_files(notes_dir: Path) -> Iterable[tuple[str, str]]:
    for markdown_path in sorted(chain(notes_dir.rglob("*.md"), notes_dir.rglob("*.markdown"))):
        if not markdown_path.is_file():
            continue
        text = markdown_path.read_text(encoding="utf-8")
        yield markdown_path.relative_to(notes_dir).as_posix(), text


def tokenize_text(text: str) -> list[str]:
    text = text.replace("\r\n", "\n").strip()
    if not text:
        return []
    return re.split(r"(\s+)", text)


def chunk_text(text: str) -> list[str]:
    tokens = tokenize_text(text)
    if not tokens:
        return []

    chunks: list[str] = []
    start = 0
    while start < len(tokens):
        end = start
        size = 0
        chunk_tokens: list[str] = []
        while end < len(tokens) and size < CHUNK_SIZE:
            chunk_tokens.append(tokens[end])
            size += len(tokens[end])
            end += 1

        chunk = "".join(chunk_tokens).strip()
        if chunk:
            chunks.append(chunk)

        if end >= len(tokens):
            break

        start = max(0, end - CHUNK_OVERLAP)

    return chunks


def ingest_notes() -> None:
    create_db_and_tables()
    notes = list(load_markdown_files(NOTES_DIR))
    if not notes:
        logging.warning("No markdown notes found in %s", NOTES_DIR)
        return

    logging.info("Found %d markdown files in %s", len(notes), NOTES_DIR)

    with SessionLocal() as session:
        session.query(Chunk).delete()
        session.query(Document).delete()
        session.commit()

        total_chunks = 0
        for filename, content in notes:
            logging.info("Ingesting document: %s", filename)
            document = Document(filename=filename)
            session.add(document)
            session.flush()

            for chunk_text_content in chunk_text(content):
                embedding = encode_text(chunk_text_content)
                record = Chunk(
                    document_id=document.id,
                    chunk_text=chunk_text_content,
                    embedding=json.dumps(embedding),
                )
                session.add(record)
                total_chunks += 1

        session.commit()
        logging.info("Ingested %d documents with %d chunks", len(notes), total_chunks)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    try:
        ingest_notes()
    except Exception as error:
        logging.error("Ingestion failed: %s", error)
        sys.exit(1)
