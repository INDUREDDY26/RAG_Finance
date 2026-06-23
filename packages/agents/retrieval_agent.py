from __future__ import annotations

from packages.access_control.enforcement import pinecone_classification_filter
from packages.agents.state import AgentState
from packages.embeddings.openai_embedder import OpenAIEmbedder
from packages.vectorstore.pinecone_store import PineconeStore

TOP_K = 6

_embedder: OpenAIEmbedder | None = None
_store: PineconeStore | None = None


def _get_embedder() -> OpenAIEmbedder:
    global _embedder
    if _embedder is None:
        _embedder = OpenAIEmbedder()
    return _embedder


def _get_store() -> PineconeStore:
    global _store
    if _store is None:
        _store = PineconeStore()
    return _store


def retrieval_agent(state: AgentState) -> AgentState:
    query_embedding = _get_embedder().embed_one(state["query"])
    metadata_filter = pinecone_classification_filter(state["user"])
    chunks = _get_store().query(query_embedding, top_k=TOP_K, metadata_filter=metadata_filter)
    return {**state, "retrieved_chunks": chunks}
