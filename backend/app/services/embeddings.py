"""Dense embeddings for semantic search.

Two real backends and one off switch:

* ``local``  - BAAI/bge-small-en-v1.5 through fastembed (ONNX, CPU, no key; ``pip install fastembed``).
* ``openai`` - text-embedding-3-small through the OpenAI API.
* ``none``   - lexical (BM25) search only.

``auto`` picks ``local`` if fastembed is installed, then ``openai`` if a key is set, else ``none``.
Vectors are L2-normalised so cosine similarity is a dot product.
"""

from __future__ import annotations

import importlib.util
from typing import Protocol

import httpx
import numpy as np

from app.core.config import get_settings


class Embedder(Protocol):
    name: str

    def embed(self, texts: list[str]) -> np.ndarray: ...


def _normalise(matrix: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    return (matrix / np.where(norms == 0, 1, norms)).astype(np.float32)


class LocalEmbedder:
    name = "local:bge-small-en-v1.5"
    _model = None

    def embed(self, texts: list[str]) -> np.ndarray:
        if LocalEmbedder._model is None:
            from fastembed import TextEmbedding

            LocalEmbedder._model = TextEmbedding("BAAI/bge-small-en-v1.5")
        return _normalise(np.array(list(LocalEmbedder._model.embed(texts))))


class OpenAIEmbedder:
    name = "openai:text-embedding-3-small"

    def __init__(self, api_key: str) -> None:
        self.api_key = api_key

    def embed(self, texts: list[str]) -> np.ndarray:
        response = httpx.post(
            "https://api.openai.com/v1/embeddings",
            headers={"Authorization": f"Bearer {self.api_key}"},
            json={"model": "text-embedding-3-small", "input": texts},
            timeout=30,
        )
        response.raise_for_status()
        return _normalise(np.array([row["embedding"] for row in response.json()["data"]]))


def get_embedder() -> Embedder | None:
    settings = get_settings()
    backend = settings.embedding_backend
    if backend == "none":
        return None
    has_local = importlib.util.find_spec("fastembed") is not None
    if backend in ("auto", "local") and has_local:
        return LocalEmbedder()
    if backend in ("auto", "openai") and settings.openai_api_key:
        return OpenAIEmbedder(settings.openai_api_key)
    return None


def to_bytes(vector: np.ndarray) -> bytes:
    return vector.astype(np.float32).tobytes()


def from_bytes(blob: bytes) -> np.ndarray:
    return np.frombuffer(blob, dtype=np.float32)
