from __future__ import annotations

from packages.agents.state import AgentState

MAX_RETRIES = 2
MIN_CHUNKS_REQUIRED = 1


def validation_agent(state: AgentState) -> AgentState:
    """Pre-generation sufficiency check: is there enough retrieved context to answer?

    Day-1 implementation is a cheap heuristic (chunk count); an LLM-as-judge
    relevance check is a natural Phase 2+ upgrade once eval data exists to tune it.
    """
    chunks = state.get("retrieved_chunks", [])
    sufficient = len(chunks) >= MIN_CHUNKS_REQUIRED
    return {
        **state,
        "validation_result": {"sufficient": sufficient, "chunk_count": len(chunks)},
    }


def should_retry(state: AgentState) -> str:
    result = state.get("validation_result", {})
    retry_count = state.get("retry_count", 0)
    if not result.get("sufficient") and retry_count < MAX_RETRIES:
        return "retry"
    return "proceed"
