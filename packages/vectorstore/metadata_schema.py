from __future__ import annotations

from packages.chunking.base import Chunk


def to_pinecone_metadata(chunk: Chunk) -> dict:
    meta = chunk.metadata
    return {
        "source_id": meta.source_id,
        "source_type": meta.source_type,
        "chunk_type": meta.chunk_type,
        "classification": meta.classification,
        "text": chunk.text,
        **{k: v for k, v in meta.extra.items() if isinstance(v, (str, int, float, bool))},
    }


def from_pinecone_match(match: dict) -> Chunk:
    from packages.chunking.base import ChunkMetadata

    md = match["metadata"]
    text = md.pop("text")
    known = {"source_id", "source_type", "chunk_type", "classification"}
    extra = {k: v for k, v in md.items() if k not in known}
    return Chunk(
        chunk_id=match["id"],
        text=text,
        metadata=ChunkMetadata(
            source_id=md["source_id"],
            source_type=md["source_type"],
            chunk_type=md.get("chunk_type", "prose"),
            classification=md.get("classification", "public"),
            extra=extra,
        ),
    )
