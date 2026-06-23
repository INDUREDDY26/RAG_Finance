from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from config import settings
from packages.audit.models import AuditRecord, Base

_engine = create_engine(settings.audit_db_url)
Base.metadata.create_all(_engine)
_Session = sessionmaker(bind=_engine)


def log_query(
    *,
    user_id: str,
    query_text: str,
    retrieved_chunk_ids: list[str],
    structured_query_executed: str | None,
    model_used: str | None,
    response_text: str | None,
    guardrail_flags: list[str],
    latency_seconds: float,
) -> str:
    audit_id = str(uuid.uuid4())
    record = AuditRecord(
        audit_id=audit_id,
        timestamp=datetime.now(timezone.utc),
        user_id=user_id,
        query_text=query_text,
        retrieved_chunk_ids=retrieved_chunk_ids,
        structured_query_executed=structured_query_executed,
        model_used=model_used,
        response_text=response_text,
        guardrail_flags=guardrail_flags,
        latency_seconds=latency_seconds,
    )
    with _Session() as session:
        session.add(record)
        session.commit()
    return audit_id
