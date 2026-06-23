from __future__ import annotations

import time

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from packages.access_control.models import Role, UserContext
from packages.agents.graph import get_graph
from packages.audit.logger import log_query
from packages.guardrails.prompt_filter import screen_prompt

router = APIRouter()


class QueryRequest(BaseModel):
    user_id: str = "demo-user"
    query: str
    max_classification: str = "public"


class QueryResponse(BaseModel):
    answer: str
    chunk_ids_used: list[str]
    model_used: str
    guardrail_flags: list[str]
    audit_id: str


@router.post("/query", response_model=QueryResponse)
def query(request: QueryRequest) -> QueryResponse:
    prompt_flags = screen_prompt(request.query)
    if prompt_flags:
        raise HTTPException(status_code=400, detail={"message": "query rejected by prompt filter", "flags": prompt_flags})

    start = time.monotonic()
    user = UserContext(user_id=request.user_id, role=Role(name="default", max_classification=request.max_classification))
    graph = get_graph()
    result = graph.invoke({"query": request.query, "user": user, "retry_count": 0, "guardrail_flags": prompt_flags})
    latency = time.monotonic() - start

    chunk_ids = [c.chunk_id for c in result.get("retrieved_chunks", [])]
    audit_id = log_query(
        user_id=request.user_id,
        query_text=request.query,
        retrieved_chunk_ids=chunk_ids,
        structured_query_executed=None,
        model_used=result.get("model_used"),
        response_text=result.get("response_text"),
        guardrail_flags=result.get("guardrail_flags", []),
        latency_seconds=latency,
    )

    return QueryResponse(
        answer=result.get("response_text", ""),
        chunk_ids_used=chunk_ids,
        model_used=result.get("model_used", ""),
        guardrail_flags=result.get("guardrail_flags", []),
        audit_id=audit_id,
    )
