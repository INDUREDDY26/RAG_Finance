from __future__ import annotations

from langgraph.graph import END, StateGraph

from packages.agents.context_builder import context_builder
from packages.agents.research_agent import research_agent
from packages.agents.retrieval_agent import retrieval_agent
from packages.agents.state import AgentState
from packages.agents.validation_agent import should_retry, validation_agent
from packages.guardrails.output_validator import validate_output
from packages.guardrails.pii_masking import mask_pii
from packages.llm.openai_client import OpenAIChatClient

SYSTEM_PROMPT = (
    "You are a financial research assistant. Answer using ONLY the provided context. "
    "Cite every factual claim with the bracketed chunk id it came from, e.g. [chunk-id]. "
    "If the context is insufficient, say so explicitly rather than guessing."
)

_llm: OpenAIChatClient | None = None


def _get_llm() -> OpenAIChatClient:
    global _llm
    if _llm is None:
        _llm = OpenAIChatClient()
    return _llm


def _increment_retry(state: AgentState) -> AgentState:
    return {**state, "retry_count": state.get("retry_count", 0) + 1}


def _llm_node(state: AgentState) -> AgentState:
    user_prompt = f"Context:\n{state['final_context']}\n\nQuestion: {state['query']}"
    response_text = _get_llm().complete(system_prompt=SYSTEM_PROMPT, user_prompt=user_prompt)
    return {**state, "response_text": response_text, "model_used": _get_llm().name}


def _guardrails_output_node(state: AgentState) -> AgentState:
    response_text = state["response_text"]
    masked_text, pii_entities = mask_pii(response_text)
    validation = validate_output(masked_text, state.get("retrieved_chunks", []))

    flags = list(state.get("guardrail_flags", []))
    if pii_entities:
        flags.append(f"pii_masked:{','.join(pii_entities)}")
    flags.extend(validation["flags"])

    return {**state, "response_text": masked_text, "guardrail_flags": flags}


def build_graph():
    graph = StateGraph(AgentState)

    graph.add_node("retrieval_agent", retrieval_agent)
    graph.add_node("research_agent", research_agent)
    graph.add_node("context_builder", context_builder)
    graph.add_node("validation_agent", validation_agent)
    graph.add_node("increment_retry", _increment_retry)
    graph.add_node("llm_call", _llm_node)
    graph.add_node("guardrails_output", _guardrails_output_node)

    graph.set_entry_point("retrieval_agent")
    graph.add_edge("retrieval_agent", "research_agent")
    graph.add_edge("research_agent", "context_builder")
    graph.add_edge("context_builder", "validation_agent")

    graph.add_conditional_edges(
        "validation_agent",
        should_retry,
        {"retry": "increment_retry", "proceed": "llm_call"},
    )
    graph.add_edge("increment_retry", "retrieval_agent")
    graph.add_edge("llm_call", "guardrails_output")
    graph.add_edge("guardrails_output", END)

    return graph.compile()


_compiled_graph = None


def get_graph():
    global _compiled_graph
    if _compiled_graph is None:
        _compiled_graph = build_graph()
    return _compiled_graph
