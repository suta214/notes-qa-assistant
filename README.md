# Notes Q&A Assistant

A small production-style Retrieval-Augmented Generation (RAG) app that answers questions from a folder of Markdown notes.

## Architecture

- Frontend: React + Vite + TypeScript
- Backend: Python + FastAPI
- Database: SQLite + SQLAlchemy ORM
- Embeddings: OpenAI `text-embedding-3-small`
- LLM: OpenAI Chat Completions API

## Folder Structure

- `backend/`
  - `app/`
    - `main.py` - FastAPI app entrypoint
    - `config.py` - configuration and environment settings
    - `database.py` - SQLAlchemy engine and base
    - `models.py` - normalized ORM models for documents and chunks
    - `schemas.py` - request/response models using Pydantic
    - `embeddings.py` - OpenAI embedding helpers and cosine similarity
    - `retrieval.py` - manual retrieval over stored chunks
    - `llm.py` - OpenAI chat prompt logic
    - `services/` - business logic for answering questions
    - `routers/` - API route definitions
    - `tests/` - pytest coverage for core behaviors
  - `ingest.py` - markdown ingestion script
  - `requirements.txt` - Python dependencies
- `frontend/`
  - `src/` - React application source
  - `public/` - static assets
  - `package.json` - frontend dependencies and scripts
- `.env.example` - environment variables example

## Setup

### Backend

1. Create a Python environment:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Copy env example:

```powershell
copy ..\.env.example .env
```

3. Set `OPENAI_API_KEY` in `.env`.

### Frontend

```powershell
cd frontend
npm install
```

## Running

### Ingest notes

Place Markdown files in the repository `notes/` folder, then run:

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
python ingest.py
```

### Start backend

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload
```

### Start frontend

```powershell
cd frontend
npm run dev
```

## API

POST `/query`

Request:

```json
{
  "question": "..."
}
```

Response:

```json
{
  "answer": "...",
  "sources": [
    {
      "filename": "planning.md",
      "chunk_id": 5,
      "chunk_text": "..."
    }
  ]
}
```

## Testing

From `backend/`:

```powershell
.\.venv\Scripts\Activate.ps1
pytest
```

## Notes

- The assistant replies with exactly `I don't know.` when no note content matches.
- Retrieval uses manual cosine similarity over stored embeddings.
- No forbidden libraries like LangChain, FAISS, Chroma, or Pinecone are used.

## Future improvements

- Add incremental ingestion for large note collections.
- Add chunk provenance and text previews in the API.
- Add user authentication and rate limiting.
