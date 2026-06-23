from __future__ import annotations

from openai import OpenAI

from config import settings
from packages.embeddings.base import EmbeddingProvider


class OpenAIEmbedder(EmbeddingProvider):
    def __init__(self) -> None:
        self._client = OpenAI(api_key=settings.openai_api_key)
        self._model = settings.openai_embedding_model

    def embed(self, texts: list[str]) -> list[list[float]]:
        response = self._client.embeddings.create(model=self._model, input=texts)
        return [item.embedding for item in response.data]

    def embed_one(self, text: str) -> list[float]:
        return self.embed([text])[0]
