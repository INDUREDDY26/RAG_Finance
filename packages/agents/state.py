from __future__ import annotations

from typing import Any, TypedDict

from packages.access_control.models import UserContext
from packages.chunking.base import Chunk


class AgentState(TypedDict, total=False):
    query: str
    user: UserContext
    retrieved_chunks: list[Chunk]
    structured_findings: list[str]
    final_context: str
    validation_result: dict[str, Any]
    retry_count: int
    model_used: str
    response_text: str
    guardrail_flags: list[str]
