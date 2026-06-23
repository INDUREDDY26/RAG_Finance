from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

ChunkType = Literal["prose", "table", "row"]


class ChunkMetadata(BaseModel):
    source_id: str
    source_type: str  # "sec_filing" | "research_report" | "news" | "sql_server"
    chunk_type: ChunkType = "prose"
    classification: str = "public"  # "public" | "internal" | "restricted"
    extra: dict[str, Any] = Field(default_factory=dict)


class Chunk(BaseModel):
    chunk_id: str
    text: str
    metadata: ChunkMetadata
