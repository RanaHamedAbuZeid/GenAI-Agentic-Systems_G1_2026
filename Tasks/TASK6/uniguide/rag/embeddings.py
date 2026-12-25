"""Step 2a - Turn text into vectors (embeddings).

We use the plain `openai` client library ONLY to send the request.
It points to Gemini's OpenAI-compatible endpoint (free API key).
"""

import os
from pathlib import Path

import numpy as np
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(Path(__file__).resolve().parents[1] / ".env")   # secrets live in .env, never in code

BASE_URL = os.getenv("LLM_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "gemini-embedding-001")
BATCH_SIZE = 50


def get_client() -> OpenAI:
    api_key = os.getenv("LLM_API_KEY") or os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("LLM_API_KEY is missing. Copy .env.example to .env and add your key.")
    return OpenAI(api_key=api_key, base_url=BASE_URL, timeout=60, max_retries=1)   # never hang forever


def embed_texts(texts: list[str]) -> np.ndarray:
    """Return one vector per text, as a 2-D numpy array (n_texts x dim)."""
    client = get_client()
    vectors = []
    for start in range(0, len(texts), BATCH_SIZE):
        batch = texts[start:start + BATCH_SIZE]
        response = client.embeddings.create(model=EMBEDDING_MODEL, input=batch)
        vectors.extend(item.embedding for item in response.data)
    return np.array(vectors, dtype=np.float32)
