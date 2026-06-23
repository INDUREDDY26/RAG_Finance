from __future__ import annotations

from pinecone import Pinecone, ServerlessSpec

from config import settings
from packages.chunking.base import Chunk
from packages.vectorstore.base import VectorStore
from packages.vectorstore.metadata_schema import from_pinecone_match, to_pinecone_metadata


class PineconeStore(VectorStore):
    def __init__(self) -> None:
        self._client = Pinecone(api_key=settings.pinecone_api_key)
        self._index_name = settings.pinecone_index_name
        self._ensure_index()
        self._index = self._client.Index(self._index_name)

    def _ensure_index(self) -> None:
        existing = {idx["name"] for idx in self._client.list_indexes()}
        if self._index_name not in existing:
            self._client.create_index(
                name=self._index_name,
                dimension=settings.embedding_dimension,
                metric="cosine",
                spec=ServerlessSpec(cloud=settings.pinecone_cloud, region=settings.pinecone_region),
            )

    def upsert(self, chunks: list[Chunk], embeddings: list[list[float]]) -> None:
        vectors = [
            {"id": chunk.chunk_id, "values": embedding, "metadata": to_pinecone_metadata(chunk)}
            for chunk, embedding in zip(chunks, embeddings)
        ]
        self._index.upsert(vectors=vectors)

    def query(self, embedding: list[float], top_k: int, metadata_filter: dict | None = None) -> list[Chunk]:
        result = self._index.query(
            vector=embedding,
            top_k=top_k,
            include_metadata=True,
            filter=metadata_filter,
        )
        return [from_pinecone_match(match.to_dict() if hasattr(match, "to_dict") else dict(match)) for match in result["matches"]]
