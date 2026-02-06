import hashlib
from typing import Iterable

from app.config import settings


class EmbeddingProvider:
    """Deterministic lightweight embedding for MVP and tests."""

    def __init__(self, dim: int | None = None):
        self.dim = dim or settings.embedding_dim

    def embed(self, text: str) -> list[float]:
        vector = [0.0] * self.dim
        tokens = [t for t in text.lower().split() if t]
        if not tokens:
            return vector

        for token in tokens:
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            idx = int.from_bytes(digest[:4], "big") % self.dim
            sign = 1.0 if digest[4] % 2 == 0 else -1.0
            vector[idx] += sign

        norm = sum(x * x for x in vector) ** 0.5
        if norm == 0:
            return vector
        return [x / norm for x in vector]

    def batch_embed(self, texts: Iterable[str]) -> list[list[float]]:
        return [self.embed(t) for t in texts]
