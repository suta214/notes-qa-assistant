from __future__ import annotations

import logging
import os
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = BACKEND_DIR.parent
load_dotenv(BACKEND_DIR / ".env")

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
OPENAI_PLACEHOLDER_KEY = "your-openai-api-key-here"
if not OPENAI_API_KEY or OPENAI_API_KEY == OPENAI_PLACEHOLDER_KEY:
    logging.warning(
        "OPENAI_API_KEY is not configured or contains a placeholder value. "
        "Set OPENAI_API_KEY in backend/.env or environment."
    )

DATABASE_URL = f"sqlite:///{BACKEND_DIR / 'notes.db'}"
OPENAI_EMBEDDING_MODEL = os.environ.get("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
OPENAI_CHAT_MODEL = os.environ.get("OPENAI_CHAT_MODEL", "gpt-3.5-turbo")
SIMILARITY_THRESHOLD = float(os.environ.get("SIMILARITY_THRESHOLD", "0.3"))
MAX_RETRIEVAL_K = int(os.environ.get("MAX_RETRIEVAL_K", "3"))
NOTES_DIR = PROJECT_ROOT / "notes"
LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")

if not NOTES_DIR.exists():
    logging.warning("Notes directory does not exist: %s", NOTES_DIR)
