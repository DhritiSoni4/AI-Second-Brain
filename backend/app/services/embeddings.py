"""Dense embeddings for semantic search.

Two real backends and one off switch, both exposed through LangChain's ``Embeddings`` interface:

* ``local``  - BAAI/bge-small-en-v1.5 through fastembed (ONNX, CPU, no key; ``pip install fastembed``).
* ``openai`` - text-embedding-3-small through the OpenAI API (``langchain-openai``).
* ``none``   - lexical (BM25) search only.

``auto`` picks ``local`` if fastembed is installed, then ``openai`` if a key is set, else ``none``.
Vectors are L2-normalised so cosine similarity is a dot product.
"""

from __future__ import annotations

import importlib.util
from typing import Protocol

import numpy as np
from langchain_core.embeddings import Embeddings

from app.core.config import get_settings


class Embedder(Protocol):
    name: str

    def embed(self, texts: list[str]) -> np.ndarray: ...


def _normalise(matrix: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    return (matrix / np.where(norms == 0, 1, norms)).astype(np.float32)


class FastEmbedEmbeddings(Embeddings):
    """BAAI/bge-small-en-v1.5 on CPU (fastembed/ONNX) behind LangChain's ``Embeddings`` interface."""

    _model = None

    def _encode(self, texts: list[str]) -> list[list[float]]:
        if FastEmbedEmbeddings._model is None:
            from fastembed import TextEmbedding

            FastEmbedEmbeddings._model = TextEmbedding("BAAI/bge-small-en-v1.5")
        return [vector.tolist() for vector in FastEmbedEmbeddings._model.embed(texts)]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return self._encode(texts)

    def embed_query(self, text: str) -> list[float]:
        return self._encode([text])[0]


class LangChainEmbedder:
    """Adapts any LangChain ``Embeddings`` object to Orbit's ``Embedder`` (L2-normalised)."""

    def __init__(self, embeddings: Embeddings, name: str) -> None:
        self.embeddings = embeddings
        self.name = name

    def embed(self, texts: list[str]) -> np.ndarray:
        return _normalise(np.array(self.embeddings.embed_documents(texts)))


def get_embedder() -> Embedder | None:
    settings = get_settings()
    backend = settings.embedding_backend
    if backend == "none":
        return None
    has_local = importlib.util.find_spec("fastembed") is not None
    if backend in ("auto", "local") and has_local:
        return LangChainEmbedder(FastEmbedEmbeddings(), "local:bge-small-en-v1.5")
    if backend in ("auto", "openai") and settings.openai_api_key:
        from langchain_openai import OpenAIEmbeddings

        model = OpenAIEmbeddings(model="text-embedding-3-small", api_key=settings.openai_api_key)
        return LangChainEmbedder(model, "openai:text-embedding-3-small")
    return None


def to_bytes(vector: np.ndarray) -> bytes:
    return vector.astype(np.float32).tobytes()


def from_bytes(blob: bytes) -> np.ndarray:
    return np.frombuffer(blob, dtype=np.float32)
