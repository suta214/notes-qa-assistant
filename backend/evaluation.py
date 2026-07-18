from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from app.embeddings import encode_text
from app.llm import generate_answer
from app.retrieval import retrieve_top_chunks
from app.database import SessionLocal


def load_evaluation_queries() -> list[tuple[str, bool]]:
    return [
        ("What is the purpose of the assistant?", True),
        ("What model is used for embeddings?", True),
        ("What is the launch date of the project?", False),
        ("How many markdown files are in the notes folder?", False),
        ("What should the assistant answer when information is missing?", True),
        ("Where is the database stored?", True),
        ("Who developed the application?", False),
        ("What backend framework is used?", True),
    ]


@dataclass
class EvaluationResult:
    question: str
    expected_answerable: bool
    actual_answer: str


def run_evaluation() -> None:
    results: list[EvaluationResult] = []
    session = SessionLocal()

    for question, expected in load_evaluation_queries():
        query_embedding = encode_text(question)
        chunks = retrieve_top_chunks(session, query_embedding, k=3)

        if not chunks or chunks[0]["score"] < 0.78:
            actual_answer = "I don't know."
        else:
            actual_answer = generate_answer(question, [result["chunk"] for result in chunks])

        results.append(EvaluationResult(question=question, expected_answerable=expected, actual_answer=actual_answer))

    session.close()
    correct = 0
    for result in results:
        is_unknown = result.actual_answer.strip() == "I don't know."
        if is_unknown == (not result.expected_answerable):
            correct += 1
        print(f"Q: {result.question}\nA: {result.actual_answer}\n")

    print(f"Accuracy: {correct}/{len(results)}")


if __name__ == "__main__":
    run_evaluation()
