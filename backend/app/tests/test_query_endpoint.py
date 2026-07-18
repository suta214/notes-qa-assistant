from __future__ import annotations

import json

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.main import app
from app.models import Chunk, Document
from app.routers.query import get_db


def setup_in_memory_session():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    return sessionmaker(bind=engine)()


def test_query_endpoint_empty_question():
    client = TestClient(app)
    response = client.post("/query", json={"question": ""})
    assert response.status_code == 422


def test_query_endpoint_unknown_question(monkeypatch):
    session = setup_in_memory_session()
    document = Document(filename="test.md")
    session.add(document)
    session.flush()
    session.add(
        Chunk(
            document_id=document.id,
            chunk_text="dummy chunk",
            embedding=json.dumps([0.0, 0.0, 0.0]),
        )
    )
    session.commit()

    def fake_answer_question(question: str, db):
        return "I don't know.", []

    monkeypatch.setattr("app.services.answer_question", fake_answer_question)

    client = TestClient(app)
    response = client.post("/query", json={"question": "What is not in notes?"})
    assert response.status_code == 200
    assert response.json()["answer"] == "I don't know."
    assert response.json()["sources"] == []
