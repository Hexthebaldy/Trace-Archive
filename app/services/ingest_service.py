from sqlalchemy.orm import Session

from app.embeddings.provider import EmbeddingProvider
from app.models.dto import ExperienceUpsertRequest, UpsertResponse
from app.repositories.chunk_repo import ChunkRepository
from app.repositories.experience_repo import ExperienceRepository
from app.services.chunking import chunk_text


class IngestService:
    def __init__(self, db: Session):
        self.db = db
        self.experience_repo = ExperienceRepository(db)
        self.chunk_repo = ChunkRepository(db)
        self.embedding_provider = EmbeddingProvider()

    def upsert_experience(self, payload: ExperienceUpsertRequest) -> UpsertResponse:
        experience = self.experience_repo.create(payload)

        searchable_text = "\n\n".join(
            [payload.title, payload.problem, payload.analysis_process, payload.solution, payload.takeaways]
        )
        chunks = chunk_text(searchable_text)
        embeddings = self.embedding_provider.batch_embed(chunks)

        chunk_count = self.chunk_repo.replace_chunks(
            experience_id=experience.id,
            tags=payload.tags,
            chunks=chunks,
            embeddings=embeddings,
        )
        self.db.commit()

        return UpsertResponse(experience_id=experience.id, chunk_count=chunk_count)
