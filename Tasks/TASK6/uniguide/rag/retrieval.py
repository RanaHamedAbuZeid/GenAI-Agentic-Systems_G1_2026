"""Step 2b - Store the vectors and find the most similar chunks.

Storage (our own, no vector DB):
    data/index_vectors.npy  -> the vectors (one row per chunk)
    data/index_chunks.json  -> the chunk text + metadata (same order)

Similarity = cosine similarity. If every vector is normalised to length 1,
cosine similarity is simply a dot product:   score = V . q
"""

import json
from pathlib import Path

import numpy as np

from rag.embeddings import embed_texts

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
VECTORS_FILE = DATA_DIR / "index_vectors.npy"
CHUNKS_FILE = DATA_DIR / "index_chunks.json"
TOP_K = 3


def _normalise(vectors: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    return vectors / np.clip(norms, 1e-12, None)


def build_index(chunks: list[dict], embed=embed_texts) -> int:
    """Embed every chunk and save vectors + chunks to disk."""
    vectors = _normalise(embed([c["text"] for c in chunks]))
    DATA_DIR.mkdir(exist_ok=True)
    np.save(VECTORS_FILE, vectors)
    CHUNKS_FILE.write_text(json.dumps(chunks, ensure_ascii=False, indent=2), encoding="utf-8")
    return len(chunks)


def index_exists() -> bool:
    return VECTORS_FILE.exists() and CHUNKS_FILE.exists()


def load_index():
    vectors = np.load(VECTORS_FILE)
    chunks = json.loads(CHUNKS_FILE.read_text(encoding="utf-8"))
    return vectors, chunks


def search(query: str, k: int = TOP_K, embed=embed_texts) -> list[dict]:
    """Embed the query, compare with all chunks, return the top-k with scores."""
    if not index_exists():
        return []
    vectors, chunks = load_index()
    query_vector = _normalise(embed([query]))[0]
    scores = vectors @ query_vector                 # cosine similarity per chunk
    best = np.argsort(scores)[::-1][:k]             # highest scores first
    return [{**chunks[i], "score": round(float(scores[i]), 3)} for i in best]
