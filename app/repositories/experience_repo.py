from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.db_models import Experience
from app.models.dto import ExperienceUpsertRequest


class ExperienceRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, payload: ExperienceUpsertRequest) -> Experience:
        row = Experience(
            title=payload.title,
            problem=payload.problem,
            analysis_process=payload.analysis_process,
            solution=payload.solution,
            takeaways=payload.takeaways,
            tags_json=payload.tags,
            author=payload.author,
            status=1,
        )
        self.db.add(row)
        self.db.flush()
        return row

    def get(self, experience_id: int) -> Experience | None:
        stmt = select(Experience).where(Experience.id == experience_id, Experience.status == 1)
        return self.db.scalar(stmt)

    def list_all_tags(self) -> list[str]:
        stmt = select(Experience.tags_json).where(Experience.status == 1)
        rows = self.db.execute(stmt).scalars().all()
        unique = sorted({tag for tags in rows for tag in (tags or [])})
        return unique
