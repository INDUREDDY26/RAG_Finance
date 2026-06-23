from __future__ import annotations

from packages.access_control.models import CLASSIFICATION_RANK, UserContext


def pinecone_classification_filter(user: UserContext) -> dict:
    allowed = [c for c, rank in CLASSIFICATION_RANK.items() if rank <= CLASSIFICATION_RANK[user.role.max_classification]]
    return {"classification": {"$in": allowed}}
