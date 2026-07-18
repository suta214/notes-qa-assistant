# Notes Q&A Assistant

A polished production-style AI assistant for answering questions from a personal collection of Markdown notes.

This project combines modern React UI with a lightweight Python FastAPI backend, using OpenAI embeddings and semantic retrieval to deliver accurate answers with transparent source citations.

## Features

- Markdown note ingestion
- OpenAI embeddings for semantic search
- Semantic retrieval with cosine similarity over stored chunks
- Retrieval-Augmented Generation (RAG) answering
- Source citations with chunk-level provenance
- Responsive React + Vite frontend with polished UI
- Lightweight FastAPI backend with SQLite persistence

## Architecture

- Frontend: React + Vite + TypeScript
- Backend: Python + FastAPI
- Persistence: SQLite with SQLAlchemy ORM
- Embeddings: OpenAI `text-embedding-3-small`
- LLM: OpenAI Chat Completions API

## Repository Structure

- `backend/`
  - `app/` – API and service implementation
  - `ingest.py` – markup ingestion pipeline for Markdown notes
  - `requirements.txt` – Python dependencies
- `frontend/`
  - `src/` – React application source
  - `public/` – static assets
  - `package.json` – frontend dependencies and scripts
- `.env.example` – environment variable template
- `notes/` – markdown notes used for ingestion

## Setup

### Backend

1. Create and activate the Python environment:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Create a local environment file:

```powershell
copy ..\.env.example .env
```

3. Update `.env` with your OpenAI API key and settings.

### Frontend

```powershell
cd frontend
npm install
```

## Development

### Ingest notes

Add Markdown files to the `notes/` folder, then run:

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
python ingest.py
```

### Start the backend

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload
```

### Start the frontend

```powershell
cd frontend
npm run dev
```

## API

### Query endpoint

POST `/query`

#### Request

```json
{
  "question": "What does the project do?"
}
```

#### Response

```json
{
  "answer": "...",
  "sources": [
    {
      "filename": "project-overview.md",
      "chunk_id": 2,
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

- The assistant returns `I don't know.` if no relevant note content is found.
- The system uses direct cosine similarity over stored embeddings rather than an external vector database.
- `.env` is ignored and `.env.example` contains placeholder values only.

## Submission Ready

This repository is prepared for GitHub submission with a complete frontend and backend implementation, clear setup steps, and a polished README for reviewers.
