from __future__ import annotations

from packages.chunking.sec_filing_chunker import chunk_filing
from packages.embeddings.openai_embedder import OpenAIEmbedder
from packages.ingestion.connectors.sec_edgar import FilingDocument
from packages.vectorstore.pinecone_store import PineconeStore


def ingest_filing(filing: FilingDocument) -> int:
    """Chunk a filing, embed the chunks, and upsert them into the vector store. Returns chunk count."""
    chunks = chunk_filing(filing)
    if not chunks:
        return 0
    embedder = OpenAIEmbedder()
    embeddings = embedder.embed([chunk.text for chunk in chunks])
    store = PineconeStore()
    store.upsert(chunks, embeddings)
    return len(chunks)
