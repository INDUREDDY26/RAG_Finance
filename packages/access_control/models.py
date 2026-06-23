from __future__ import annotations

from pydantic import BaseModel

CLASSIFICATION_RANK = {"public": 0, "internal": 1, "restricted": 2}


class Role(BaseModel):
    name: str
    max_classification: str = "public"  # highest classification this role may see


class UserContext(BaseModel):
    user_id: str
    role: Role

    def can_access(self, classification: str) -> bool:
        return CLASSIFICATION_RANK[classification] <= CLASSIFICATION_RANK[self.role.max_classification]
