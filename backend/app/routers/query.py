from __future__ import annotations

import logging
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import services
from app.database import SessionLocal
from app.schemas import QueryRequest, QueryResponse

router = APIRouter()


def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/query", response_model=QueryResponse)
def query_notes(request: QueryRequest, db: Session = Depends(get_db)) -> QueryResponse:
    logging.info("Received query request")
    try:
        answer, sources = services.answer_question(request.question, db)
        return QueryResponse(answer=answer, sources=sources)
    except ValueError as error:
        logging.warning("Validation error: %s", error)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error))
    except services.ServiceError as error:
        logging.error("Service error: %s", error.detail)
        raise HTTPException(status_code=error.status_code, detail=error.detail)
    except Exception as error:
        logging.exception("Unhandled exception in query endpoint")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")
