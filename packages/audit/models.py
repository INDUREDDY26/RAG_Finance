from __future__ import annotations

from sqlalchemy import JSON, Column, DateTime, Float, String, Text
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class AuditRecord(Base):
    __tablename__ = "audit_records"

    audit_id = Column(String, primary_key=True)
    timestamp = Column(DateTime, nullable=False)
    user_id = Column(String, nullable=False)
    query_text = Column(Text, nullable=False)
    retrieved_chunk_ids = Column(JSON, nullable=False, default=list)
    structured_query_executed = Column(Text, nullable=True)
    model_used = Column(String, nullable=True)
    response_text = Column(Text, nullable=True)
    guardrail_flags = Column(JSON, nullable=False, default=list)
    latency_seconds = Column(Float, nullable=True)
