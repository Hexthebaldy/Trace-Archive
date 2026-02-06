from datetime import datetime

from sqlalchemy.orm import Session

from app.config import settings
from app.embeddings.provider import EmbeddingProvider
from app.models.dto import SearchHit, SearchRequest, SearchResponse
from app.repositories.chunk_repo import ChunkRepository


def cosine_similarity(a: list[float], b: list[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    return sum(x * y for x, y in zip(a, b))


class SearchService:
    def __init__(self, db: Session):
        self.db = db
        self.chunk_repo = ChunkRepository(db)
        self.embedding_provider = EmbeddingProvider()

    def search(self, payload: SearchRequest) -> SearchResponse:
        top_k = payload.top_k or settings.default_top_k
        top_k = min(max(top_k, 1), 20)

        candidates = self.chunk_repo.search_candidates(tags=payload.tags, limit=settings.max_candidate_chunks)
        if not candidates:
            return SearchResponse(hits=[])

        query_vector = self.embedding_provider.embed(payload.query)

        scored_hits: list[SearchHit] = []
        now = datetime.utcnow()
        for item in candidates:
            embedding = item["embedding_json"] or []
            cosine = cosine_similarity(query_vector, embedding)

            updated_at = item["updated_at"]
            days = max((now - updated_at).days, 0) if updated_at else 365
            recency_score = 1.0 / (1.0 + days)
            final_score = 0.85 * cosine + 0.15 * recency_score

            scored_hits.append(
                SearchHit(
                    score=float(final_score),
                    chunk_id=item["chunk_id"],
                    experience_id=item["experience_id"],
                    title=item["title"],
                    chunk_text=item["chunk_text"],
                    tags=item["tags_json"] or [],
                    author=item["author"],
                    updated_at=updated_at,
                )
            )

        scored_hits.sort(key=lambda h: h.score, reverse=True)
        return SearchResponse(hits=scored_hits[:top_k])
