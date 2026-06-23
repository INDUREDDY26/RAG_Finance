from __future__ import annotations

from packages.agents.state import AgentState


def research_agent(state: AgentState) -> AgentState:
    """Phase 1 stub: no SQL Server connector yet (added in Phase 2).

    Owns structured-data tool calls and cross-document synthesis once wired up;
    for now it contributes no findings so Context Builder only merges retrieval.
    """
    return {**state, "structured_findings": []}
