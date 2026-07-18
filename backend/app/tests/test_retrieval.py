from __future__ import annotations

import json

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.database import Base
from app.embeddings import similarity
from app.models import Chunk, Document
from app.retrieval import retrieve_top_chunks


def setup_in_memory_session() -> Session:
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    return sessionmaker(bind=engine)()


def test_retrieve_top_chunks_order():
    session = setup_in_memory_session()
    doc = Document(filename="test.md")
    session.add(doc)
    session.flush()

    embeddings = [
        [1.0, 0.0, 0.0],
        [0.0, 1.0, 0.0],
        [0.0, 0.0, 1.0],
    ]

    for index, vector in enumerate(embeddings, start=1):
        session.add(Chunk(document_id=doc.id, chunk_text=f"chunk {index}", embedding=json.dumps(vector)))
    session.commit()

    query_embedding = [1.0, 0.0, 0.0]
    results = retrieve_top_chunks(session, query_embedding, k=2)

    assert len(results) == 2
    assert results[0]["chunk"].chunk_text == "chunk 1"
    assert results[0]["score"] == similarity(query_embedding, embeddings[0])
