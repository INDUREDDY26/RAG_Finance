from __future__ import annotations

from abc import ABC, abstractmethod

from packages.chunking.base import Chunk


class VectorStore(ABC):
    @abstractmethod
    def upsert(self, chunks: list[Chunk], embeddings: list[list[float]]) -> None:
        ...

    @abstractmethod
    def query(self, embedding: list[float], top_k: int, metadata_filter: dict | None = None) -> list[Chunk]:
        ...
