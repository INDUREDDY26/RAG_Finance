from __future__ import annotations

from packages.agents.state import AgentState

MAX_CONTEXT_CHARS = 12000


def context_builder(state: AgentState) -> AgentState:
    chunks = state.get("retrieved_chunks", [])
    findings = state.get("structured_findings", [])

    seen_text: set[str] = set()
    parts: list[str] = []
    total_chars = 0

    for chunk in chunks:
        if chunk.text in seen_text:
            continue
        seen_text.add(chunk.text)
        block = f"[{chunk.chunk_id}] {chunk.text}"
        if total_chars + len(block) > MAX_CONTEXT_CHARS:
            break
        parts.append(block)
        total_chars += len(block)

    for finding in findings:
        parts.append(f"[structured] {finding}")

    return {**state, "final_context": "\n\n".join(parts)}
