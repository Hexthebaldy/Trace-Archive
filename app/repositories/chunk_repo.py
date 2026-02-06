import json

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.models.db_models import ExperienceChunk


class ChunkRepository:
    def __init__(self, db: Session):
        self.db = db

    def replace_chunks(
        self,
        experience_id: int,
        tags: list[str],
        chunks: list[str],
        embeddings: list[list[float]],
    ) -> int:
        self.db.query(ExperienceChunk).filter(ExperienceChunk.experience_id == experience_id).delete()

        rows = []
        for idx, (chunk_text, embedding) in enumerate(zip(chunks, embeddings)):
            rows.append(
                ExperienceChunk(
                    experience_id=experience_id,
                    chunk_index=idx,
                    chunk_text=chunk_text,
                    tags_json=tags,
                    embedding_json=embedding,
                    token_count=len(chunk_text.split()),
                    status=1,
                )
            )

        self.db.add_all(rows)
        self.db.flush()
        return len(rows)

    def search_candidates(self, tags: list[str], limit: int) -> list[dict]:
        base_sql = """
            SELECT
              c.id AS chunk_id,
              c.experience_id,
              c.chunk_text,
              c.tags_json,
              c.embedding_json,
              e.title,
              e.author,
              e.updated_at
            FROM experience_chunks c
            JOIN experiences e ON e.id = c.experience_id
            WHERE c.status = 1 AND e.status = 1
        """
        params: dict[str, object] = {"limit": limit}

        if tags:
            # JSON_OVERLAPS ensures at least one tag matches the requested tag list.
            base_sql += " AND JSON_OVERLAPS(c.tags_json, CAST(:tags_json AS JSON)) "
            params["tags_json"] = json.dumps(tags)

        base_sql += " ORDER BY e.updated_at DESC LIMIT :limit"

        result = self.db.execute(text(base_sql), params)
        return [dict(row._mapping) for row in result]
